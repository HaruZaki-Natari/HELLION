package com.winlator.cmod.hellion

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.winlator.cmod.R

@Composable
internal fun HellionLibraryHeader(onContainers: () -> Unit) {
    var showRuntime by rememberSaveable { mutableStateOf(false) }
    val compact = LocalConfiguration.current.screenHeightDp < 500
    val colors = MaterialTheme.colorScheme
    Row(
        Modifier.fillMaxWidth()
            .background(Brush.horizontalGradient(listOf(colors.primaryContainer, colors.surface)))
            .padding(horizontal = 16.dp, vertical = if (compact) 7.dp else 12.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        Icon(painterResource(R.drawable.hellion_monochrome), null,
            Modifier.size(if (compact) 38.dp else 50.dp), tint = colors.primary)
        Column(Modifier.weight(1f)) {
            Text("HELLION", fontWeight = FontWeight.Black, letterSpacing = 3.sp,
                color = MaterialTheme.colorScheme.onSurface,
                style = if (compact) MaterialTheme.typography.titleMedium else MaterialTheme.typography.titleLarge)
            Text(stringResource(R.string.hellion_tagline), style = MaterialTheme.typography.labelSmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant)
            if (!compact) Text(stringResource(R.string.hellion_native_runtime),
                style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.primary)
        }
        TextButton(onClick = { showRuntime = true }) { Text(stringResource(R.string.hellion_runtime)) }
    }
    if (showRuntime) AlertDialog(
        onDismissRequest = { showRuntime = false },
        title = { Text(stringResource(R.string.hellion_runtime_title)) },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(14.dp)) {
                Text(stringResource(R.string.hellion_runtime_summary), color = MaterialTheme.colorScheme.primary)
                Text(stringResource(R.string.hellion_runtime_help))
            }
        },
        confirmButton = {
            TextButton(onClick = { showRuntime = false; onContainers() }) {
                Text(stringResource(R.string.hellion_containers))
            }
        },
        dismissButton = { TextButton(onClick = { showRuntime = false }) { Text(stringResource(android.R.string.ok)) } },
    )
}

@Composable
internal fun HellionTuningCard(onApply: (HellionPreset) -> Unit) {
    var pending by remember { mutableStateOf<HellionPreset?>(null) }
    val labels = mapOf(
        HellionPreset.WARDEN to stringResource(R.string.hellion_preset_stable),
        HellionPreset.RIFT to stringResource(R.string.hellion_preset_balanced),
        HellionPreset.INFERNO to stringResource(R.string.hellion_preset_inferno),
    )
    Box(Modifier.fillMaxWidth().background(MaterialTheme.colorScheme.surfaceVariant, RoundedCornerShape(18.dp))) {
        Column(Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Text(stringResource(R.string.hellion_tuning_title), style = MaterialTheme.typography.labelLarge,
                color = MaterialTheme.colorScheme.primary, fontWeight = FontWeight.Bold)
            Text(stringResource(R.string.hellion_tuning_body), style = MaterialTheme.typography.bodySmall)
            HellionPreset.values().forEach { preset ->
                OutlinedButton(onClick = { pending = preset }, modifier = Modifier.fillMaxWidth()) {
                    Text(labels.getValue(preset))
                }
            }
        }
    }
    pending?.let { preset ->
        AlertDialog(
            onDismissRequest = { pending = null },
            title = { Text(stringResource(R.string.hellion_preset_confirm, preset.name)) },
            text = { Text(stringResource(R.string.hellion_preset_warning)) },
            confirmButton = {
                TextButton(onClick = { onApply(preset); pending = null }) {
                    Text(stringResource(R.string.hellion_preset_apply))
                }
            },
            dismissButton = { TextButton(onClick = { pending = null }) { Text(stringResource(R.string.cancel)) } },
        )
    }
}
