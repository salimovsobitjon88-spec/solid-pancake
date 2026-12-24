package uz.focusguard.security

import androidx.biometric.BiometricManager
import androidx.biometric.BiometricPrompt
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Fingerprint
import androidx.compose.material.icons.filled.Lock
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import androidx.fragment.app.FragmentActivity
import uz.focusguard.FocusApp

fun hasBiometric(a: FragmentActivity) =
    BiometricManager.from(a).canAuthenticate(BiometricManager.Authenticators.BIOMETRIC_WEAK) == BiometricManager.BIOMETRIC_SUCCESS

fun showBiometric(a: FragmentActivity, onSuccess: () -> Unit) {
    if (!hasBiometric(a)) return
    val prompt = BiometricPrompt(a, ContextCompat.getMainExecutor(a), object : BiometricPrompt.AuthenticationCallback() {
        override fun onAuthenticationSucceeded(result: BiometricPrompt.AuthenticationResult) = onSuccess()
    })
    prompt.authenticate(
        BiometricPrompt.PromptInfo.Builder()
            .setTitle("FocusGuard")
            .setSubtitle("Barmoq izingizni bosing")
            .setNegativeButtonText("PIN kiritish")
            .setAllowedAuthenticators(BiometricManager.Authenticators.BIOMETRIC_WEAK)
            .build()
    )
}

@Composable
private fun PinField(value: String, label: String, onChange: (String) -> Unit) {
    OutlinedTextField(
        value = value,
        onValueChange = { v -> onChange(v.filter { it.isDigit() }.take(8)) },
        label = { Text(label) },
        singleLine = true,
        visualTransformation = PasswordVisualTransformation(),
        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.NumberPassword)
    )
}

/** To'liq ekranli qulf. PIN hali yo'q bo'lsa, avval yaratiladi. */
@Composable
fun LockScreen(title: String, onUnlock: () -> Unit) {
    val activity = LocalContext.current as FragmentActivity
    val store = (activity.application as FocusApp).secure
    var creating by remember { mutableStateOf(!store.hasPin) }
    var pin by remember { mutableStateOf("") }
    var repeat by remember { mutableStateOf("") }
    var error by remember { mutableStateOf("") }

    LaunchedEffect(Unit) { if (!creating) showBiometric(activity, onUnlock) }

    Surface(Modifier.fillMaxSize()) {
        Column(
            Modifier.fillMaxSize().safeDrawingPadding().padding(32.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center
        ) {
            Icon(Icons.Default.Lock, null, Modifier.size(64.dp), tint = MaterialTheme.colorScheme.primary)
            Spacer(Modifier.height(16.dp))
            Text(if (creating) "Zaxira PIN yarating (4–8 raqam)" else title, style = MaterialTheme.typography.titleLarge)
            Spacer(Modifier.height(16.dp))
            PinField(pin, "PIN") { pin = it; error = "" }
            if (creating) PinField(repeat, "PIN takror") { repeat = it; error = "" }
            if (error.isNotEmpty()) Text(error, color = MaterialTheme.colorScheme.error)
            Spacer(Modifier.height(16.dp))
            Button(onClick = {
                if (creating) {
                    if (pin.length < 4) error = "Kamida 4 ta raqam"
                    else if (pin != repeat) error = "PIN mos kelmadi"
                    else { store.setPin(pin); creating = false; onUnlock() }
                } else if (store.checkPin(pin)) onUnlock()
                else {
                    val wait = store.waitMillis()
                    error = if (wait > 0) "Ko'p urinish. ${wait / 1000 + 1} soniya kuting" else "PIN noto'g'ri"
                    pin = ""
                }
            }) { Text(if (creating) "Saqlash" else "Kirish") }
            if (!creating) TextButton(onClick = { showBiometric(activity, onUnlock) }) {
                Icon(Icons.Default.Fingerprint, null); Spacer(Modifier.width(8.dp)); Text("Barmoq izi")
            }
        }
    }
}
