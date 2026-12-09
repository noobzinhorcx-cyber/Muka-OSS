from pathlib import Path
import sys
base=Path(sys.argv[1])/'app/src/main/java/com/muka/optimizer'
def patch(file, changes):
    p=base/file
    s=p.read_text()
    for old,new in changes:
        if s.count(old)!=1: raise RuntimeError(f'{file}: expected one match: {old[:80]}')
        s=s.replace(old,new,1)
    p.write_text(s)
patch('MainActivity.kt',[
(' LaunchedEffect(Unit){r.refresh();r.reloadApps()}\n',' // Initial catalog and telemetry are loaded by MukaRuntime.\n'),
('notificationPermission.launch(android.Manifest.permission.POST_NOTIFICATIONS)}','runCatching { notificationPermission.launch(android.Manifest.permission.POST_NOTIFICATIONS) }.onFailure { android.util.Log.e("MukaStartup", "Notification permission request failed", it) }}')
])
patch('MukaApplication.kt',[
('''        scope.launch { AppEvents(context).changes().collect { reloadApps() } }
        scope.launch { runCatching { reloadApps(); refresh() }.onFailure { message.value = "Falha ao ler aparelho: ${it.message}" } }''','''        scope.launch {
            AppEvents(context).changes().catch { error ->
                if (error is CancellationException) throw error
                android.util.Log.e("MukaStartup", "Package events unavailable", error)
                message.value = "Atualização automática de aplicativos indisponível"
            }.collect { startupRead("Lista de aplicativos") { reloadApps() } }
        }
        scope.launch { startupRead("Lista de aplicativos") { reloadApps() } }
        scope.launch { startupRead("Informações do aparelho") { refresh() } }'''),
('    fun run(block: suspend () -> Unit) {','''    private suspend fun startupRead(label: String, block: suspend () -> Unit) {
        try { block() }
        catch (e: CancellationException) { throw e }
        catch (e: Exception) {
            android.util.Log.e("MukaStartup", label, e)
            message.value = "$label indisponível: ${e.javaClass.simpleName}"
        }
    }
    fun run(block: suspend () -> Unit) {''')
])
