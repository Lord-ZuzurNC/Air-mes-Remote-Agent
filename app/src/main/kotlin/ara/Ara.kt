package ara

import android.app.Application
import android.content.Context
import android.net.ConnectivityManager
import android.net.LinkProperties
import android.net.Network
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.core.content.edit
import io.github.lordzuzurnc.ara.link.Events
import io.github.lordzuzurnc.ara.link.Link
import io.github.lordzuzurnc.ara.link.Phone
import io.github.lordzuzurnc.ara.link.Tailnet
import io.github.lordzuzurnc.ara.link.Watcher
import java.io.File
import java.net.NetworkInterface
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.MainScope
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

class App : Application() {
    val ara by lazy { Ara(this) }
}

sealed interface Entry {
    data class Question(val text: String) : Entry
    data class Decision(val action: String, val accepted: Boolean) : Entry
    data class Answer(val text: String) : Entry
    data class Problem(val message: String) : Entry
}

data class Approval(val number: Long, val action: String, val details: String)

/** The app's state. It lives as long as the process, so that rotating the screen does not cut a question. */
class Ara(context: Context) {
    private val settings = context.getSharedPreferences("settings", Context.MODE_PRIVATE)
    private val connectivity = context.getSystemService(ConnectivityManager::class.java)
    private val directory = File(context.filesDir, "tailnet")
    private val scope: CoroutineScope = MainScope()
    private var tailnet: Tailnet? = null

    /** An ipn.State name from Tailscale, or null when not connected. */
    var network by mutableStateOf<String?>(null); private set
    var signInPage by mutableStateOf(""); private set
    var networkProblem by mutableStateOf(""); private set
    var computers by mutableStateOf(emptyList<String>()); private set

    val entries = mutableStateListOf<Entry>()
    var working by mutableStateOf(false); private set
    var approval by mutableStateOf<Approval?>(null); private set

    var controlUrl by mutableStateOf(settings.getString("controlUrl", "")!!); private set
    var computer by mutableStateOf(settings.getString("computer", "")!!); private set
    var token by mutableStateOf(settings.getString("token", "")!!); private set
    val ready get() = network == "Running" && computer.isNotEmpty() && token.isNotEmpty()

    init {
        connectivity.registerDefaultNetworkCallback(object : ConnectivityManager.NetworkCallback() {
            override fun onLinkPropertiesChanged(network: Network, properties: LinkProperties) {
                tailnet?.networkChanged(properties.interfaceName.orEmpty())
            }
        })
        if (directory.exists()) connect(controlUrl)
    }

    fun chooseComputer(name: String) { computer = name; settings.edit { putString("computer", name) } }
    fun changeToken(text: String) { token = text.trim(); settings.edit { putString("token", token) } }

    fun connect(url: String) {
        if (network != null) return
        controlUrl = url.trim()
        settings.edit { putString("controlUrl", controlUrl) }
        network = "Starting"
        networkProblem = ""
        scope.launch {
            try {
                tailnet = withContext(Dispatchers.IO) { Link.start(directory.path, "ara", controlUrl, phone, watcher) }
            } catch (e: Exception) {
                network = null
                networkProblem = e.message.orEmpty()
            }
        }
    }

    fun leave() {
        val old = tailnet ?: return
        tailnet = null
        scope.launch {
            withContext(Dispatchers.IO) {
                old.leave()
                directory.deleteRecursively()
            }
            network = null
            signInPage = ""
            computers = emptyList()
        }
    }

    fun refreshComputers() {
        val current = tailnet ?: return
        scope.launch {
            try {
                computers = withContext(Dispatchers.IO) { current.computers() }.lines().filter { it.isNotEmpty() }
            } catch (e: Exception) {
                networkProblem = e.message.orEmpty()
            }
        }
    }

    fun ask(text: String) {
        val current = tailnet ?: return
        if (working) return
        working = true
        entries += Entry.Question(text)
        scope.launch(Dispatchers.IO) {
            current.ask(computer, token, text, events)
            scope.launch {
                working = false
                approval = null
            }
        }
    }

    fun stop() { tailnet?.stop() }

    fun decide(accept: Boolean) {
        val asked = approval ?: return
        // The bridge's answer adds the entry: what it did, not what was tapped.
        approval = null
        call { approve(computer, token, asked.number, accept) }
    }

    fun newConversation() {
        if (working) return
        working = true
        call {
            newConversation(computer, token)
            scope.launch { entries.clear() }
        }.invokeOnCompletion { scope.launch { working = false } }
    }

    private fun call(action: Tailnet.() -> Unit) = scope.launch(Dispatchers.IO) {
        try {
            tailnet?.action()
        } catch (e: Exception) {
            scope.launch { entries += Entry.Problem(e.message.orEmpty()) }
        }
    }

    private val events = object : Events {
        private var action = ""
        override fun onApproval(number: Long, action: String, details: String) {
            this.action = action
            scope.launch { approval = Approval(number, action, details) }
        }
        override fun onApprovalClosed(number: Long, accepted: Boolean) {
            val entry = Entry.Decision(action, accepted)
            scope.launch {
                if (approval?.number == number) approval = null
                entries += entry
            }
        }
        override fun onAnswer(text: String) { scope.launch { entries += Entry.Answer(text) } }
        override fun onError(message: String) { scope.launch { entries += Entry.Problem(message) } }
    }

    private val watcher = object : Watcher {
        override fun onState(state: String, loginURL: String) {
            scope.launch {
                network = state
                signInPage = loginURL
                if (state == "Running") {
                    networkProblem = ""
                    refreshComputers()
                }
            }
        }
        override fun onProblem(message: String) { scope.launch { networkProblem = message } }
    }

    private val phone = object : Phone {
        override fun defaultInterface() =
            connectivity.getLinkProperties(connectivity.activeNetwork)?.interfaceName.orEmpty()

        override fun interfaces() = NetworkInterface.getNetworkInterfaces().asSequence().mapNotNull { i ->
            runCatching {
                // Go's net.Flags
                val flags = (if (i.isUp) 1 or 32 else 0) or (if (i.isLoopback) 4 else 0) or
                    (if (i.isPointToPoint) 8 else 0) or (if (i.supportsMulticast()) 16 else 0)
                val addresses = i.interfaceAddresses.map { "${it.address.hostAddress!!.substringBefore('%')}/${it.networkPrefixLength}" }
                (listOf(i.name, i.index, i.mtu, flags) + addresses).joinToString(" ")
            }.getOrNull() // it went away meanwhile
        }.joinToString("\n")
    }
}
