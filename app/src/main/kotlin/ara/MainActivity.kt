package ara

import android.content.Intent
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.selectableGroup
import androidx.compose.foundation.text.input.rememberTextFieldState
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedSecureTextField
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.RadioButton
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.dynamicDarkColorScheme
import androidx.compose.material3.dynamicLightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.keepScreenOn
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import androidx.compose.ui.window.DialogProperties
import androidx.core.net.toUri
import io.github.lordzuzurnc.ara.R

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        val ara = (application as App).ara
        setContent {
            val colors = if (isSystemInDarkTheme()) dynamicDarkColorScheme(this) else dynamicLightColorScheme(this)
            MaterialTheme(colors) {
                Surface(Modifier.fillMaxSize()) {
                    var settings by rememberSaveable { mutableStateOf(ara.computer.isEmpty() || ara.token.isEmpty()) }
                    if (settings) Settings(ara) { settings = false } else Conversation(ara) { settings = true }
                }
            }
        }
    }
}

@Composable
private fun Conversation(ara: Ara, openSettings: () -> Unit) {
    var text by rememberSaveable { mutableStateOf("") }
    val list = rememberLazyListState()
    LaunchedEffect(ara.entries.size) { if (ara.entries.isNotEmpty()) list.animateScrollToItem(ara.entries.lastIndex) }

    Column(Modifier.fillMaxSize().safeDrawingPadding().imePadding().padding(horizontal = 16.dp)) {
        FlowRow(Modifier.fillMaxWidth(), Arrangement.SpaceBetween) {
            TextButton(ara::newConversation, enabled = ara.ready && !ara.working) { Text(stringResource(R.string.new_conversation)) }
            TextButton(openSettings) { Text(stringResource(R.string.settings)) }
        }
        if (ara.network != "Running") NetworkState(ara)
        LazyColumn(Modifier.weight(1f).fillMaxWidth(), list, verticalArrangement = Arrangement.spacedBy(12.dp)) {
            if (ara.entries.isEmpty()) item { Text(stringResource(R.string.empty)) }
            items(ara.entries) { EntryText(it) }
        }
        if (ara.working) {
            Text(stringResource(R.string.working), Modifier.keepScreenOn().semantics { liveRegion = LiveRegionMode.Polite })
            LinearProgressIndicator(Modifier.fillMaxWidth().padding(vertical = 8.dp))
        }
        OutlinedTextField(text, { text = it }, Modifier.fillMaxWidth(), label = { Text(stringResource(R.string.question)) }, maxLines = 6)
        Row(Modifier.fillMaxWidth().padding(vertical = 8.dp), Arrangement.End) {
            if (ara.working) OutlinedButton(ara::stop) { Text(stringResource(R.string.stop)) }
            else Button({ ara.ask(text.trim()); text = "" }, enabled = ara.ready && text.isNotBlank()) { Text(stringResource(R.string.send)) }
        }
    }
    ara.approval?.let { key(it.number) { ApprovalDialog(it, ara::decide) } }
}

@Composable
private fun EntryText(entry: Entry) = when (entry) {
    is Entry.Question -> Text(entry.text, Modifier.padding(top = 12.dp), MaterialTheme.colorScheme.primary)
    is Entry.Decision -> Text(
        stringResource(if (entry.accepted) R.string.approval_accepted else R.string.approval_refused, entry.action),
        style = MaterialTheme.typography.bodySmall,
    )
    is Entry.Answer -> SelectionContainer { Text(entry.text, Modifier.semantics { liveRegion = LiveRegionMode.Polite }) }
    is Entry.Problem -> Text(errorText(entry.message), Modifier.semantics { liveRegion = LiveRegionMode.Polite }, MaterialTheme.colorScheme.error)
}

/** The names come from link.go. */
@Composable
private fun errorText(message: String) = when (message) {
    "unreachable" -> stringResource(R.string.error_unreachable)
    "token" -> stringResource(R.string.error_token)
    "busy" -> stringResource(R.string.error_busy)
    "silent" -> stringResource(R.string.error_silent)
    "stopped" -> stringResource(R.string.error_stopped)
    else -> message
}

@Composable
private fun ApprovalDialog(approval: Approval, decide: (Boolean) -> Unit) {
    val scroll = rememberScrollState()
    AlertDialog(
        onDismissRequest = {},
        properties = DialogProperties(dismissOnBackPress = false, dismissOnClickOutside = false),
        title = { Text(stringResource(R.string.approval_title)) },
        text = {
            Column(Modifier.verticalScroll(scroll), Arrangement.spacedBy(12.dp)) {
                Text(approval.action, fontFamily = FontFamily.Monospace, color = MaterialTheme.colorScheme.onSurface)
                Text(approval.details, fontFamily = FontFamily.Monospace, style = MaterialTheme.typography.bodySmall)
            }
        },
        // Not before the whole action has been on screen
        confirmButton = { Button({ decide(true) }, enabled = !scroll.canScrollForward) { Text(stringResource(R.string.accept)) } },
        dismissButton = { OutlinedButton({ decide(false) }) { Text(stringResource(R.string.refuse)) } },
    )
}

@Composable
private fun NetworkState(ara: Ara) {
    Text(
        stringResource(
            when (ara.network) {
                null -> R.string.state_off
                "Running" -> R.string.state_running
                "NeedsLogin" -> if (ara.signInPage.isEmpty()) R.string.state_starting else R.string.state_sign_in
                "NeedsMachineAuth" -> R.string.state_approval
                else -> R.string.state_starting
            },
        ),
        Modifier.semantics { liveRegion = LiveRegionMode.Polite },
    )
    if (ara.networkProblem.isNotEmpty()) Text(ara.networkProblem, color = MaterialTheme.colorScheme.error)
}

@Composable
private fun Settings(ara: Ara, close: () -> Unit) {
    val context = LocalContext.current
    var url by rememberSaveable { mutableStateOf(ara.controlUrl) }
    val token = rememberTextFieldState(ara.token)
    LaunchedEffect(token.text) { ara.changeToken(token.text.toString()) }
    BackHandler(onBack = close)
    LaunchedEffect(Unit) { ara.refreshComputers() }

    Column(
        Modifier.fillMaxSize().safeDrawingPadding().imePadding().verticalScroll(rememberScrollState()).padding(horizontal = 16.dp),
        Arrangement.spacedBy(12.dp),
    ) {
        TextButton(close) { Text(stringResource(R.string.back)) }

        Title(stringResource(R.string.network))
        NetworkState(ara)
        if (ara.network == null) {
            OutlinedTextField(url, { url = it }, Modifier.fillMaxWidth(), label = { Text(stringResource(R.string.control_url)) }, singleLine = true)
            Button({ ara.connect(url) }) { Text(stringResource(R.string.connect)) }
        } else {
            val page = ara.signInPage.toUri()
            if (page.scheme == "https" || page.scheme == "http")
                Button({ context.startActivity(Intent(Intent.ACTION_VIEW, page)) }) { Text(stringResource(R.string.sign_in)) }
            OutlinedButton(ara::leave) { Text(stringResource(R.string.leave)) }
        }

        Title(stringResource(R.string.bridge))
        if (ara.computers.isEmpty()) Text(stringResource(R.string.no_computer))
        Column(Modifier.selectableGroup()) {
            for (name in ara.computers) Row(
                Modifier.fillMaxWidth().selectable(name == ara.computer, role = Role.RadioButton) { ara.chooseComputer(name) }.padding(vertical = 12.dp),
                Arrangement.spacedBy(12.dp), Alignment.CenterVertically,
            ) {
                RadioButton(name == ara.computer, onClick = null)
                Text(name)
            }
        }
        if (ara.network == "Running") TextButton(ara::refreshComputers) { Text(stringResource(R.string.refresh)) }
        OutlinedSecureTextField(
            token, Modifier.fillMaxWidth(),
            label = { Text(stringResource(R.string.token)) }, supportingText = { Text(stringResource(R.string.token_help)) },
        )
    }
}

@Composable
private fun Title(text: String) = Text(text, Modifier.padding(top = 12.dp).semantics { heading() }, style = MaterialTheme.typography.titleLarge)
