from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else '.')
base=root/'app/src/main/java/com/muka/optimizer'
def patch(file, changes):
    path=base/file
    s=path.read_text()
    for old,new in changes:
        if s.count(old)!=1: raise RuntimeError(f'{file}: expected one match: {old[:80]}')
        s=s.replace(old,new,1)
    path.write_text(s)
patch('MainActivity.kt',[
('.thenBy(AppCatalog.normalize(it.label))','.thenBy { AppCatalog.normalize(it.label) }'),
('fun makeProfile()=profile.copy(', 'val validNumbers = (fps.isBlank() || fps.toIntOrNull() in setOf(30,40,45,60,90,120)) && (hz.isBlank() || hz.toFloatOrNull()?.let { it.isFinite() && it in 24f..240f } == true) && (scale.isBlank() || scale.toIntOrNull()?.let { it in 30..100 } == true)\n fun makeProfile()=profile.copy('),
('Field("Escala de renderização por pacote · %",scale,{scale=it},KeyboardType.Number)','Field("Escala de renderização por pacote · %",scale,{scale=it},KeyboardType.Number)\n if(!validNumbers) Text("Valores inválidos: FPS 30/40/45/60/90/120, Hz 24–240 e escala 30–100%; deixe em branco para não alterar.",color=MaterialTheme.colorScheme.error,fontSize=11.sp)'),
('TextButton(onClick={onPreview(makeProfile())})','TextButton(enabled=validNumbers,onClick={onPreview(makeProfile())})'),
('TextButton(onClick={onSave(makeProfile())})','TextButton(enabled=validNumbers,onClick={onSave(makeProfile())})'),
('CollatorKey(AppCatalog.normalize(it.label).firstOrNull()?.uppercaseChar()?:\'#\')','CollatorKey(AppCatalog.normalize(it.label).firstOrNull()?.uppercaseChar()?.takeIf { c -> c in \'A\'..\'Z\' } ?: \'#\')'),
('else r.catalog.launch(app.packageName)},onLongClick','else r.catalog.launch(app.packageName).onFailure { r.message.value = it.message ?: "Não foi possível abrir o app" }},onLongClick'),
('else{r.catalog.launch(app.packageName);menu=null}','else{r.catalog.launch(app.packageName).onFailure { r.message.value = it.message ?: "Não foi possível abrir o app" };menu=null}')
])
patch('platform/NotificationAccess.kt',[
('    fun state(): MusicState? = controller()?.let { c ->','    private fun canToggle(playback: PlaybackState): Boolean {\n        val action = if (playback.state == PlaybackState.STATE_PLAYING) PlaybackState.ACTION_PAUSE else PlaybackState.ACTION_PLAY\n        return playback.actions and (PlaybackState.ACTION_PLAY_PAUSE or action) != 0L\n    }\n    fun state(): MusicState? = controller()?.let { c ->'),
('playback.actions and (PlaybackState.ACTION_PLAY_PAUSE or PlaybackState.ACTION_PLAY or PlaybackState.ACTION_PAUSE) != 0L,','canToggle(playback),'),
('val actions = c.playbackState?.actions ?: 0L\n        check(actions and (PlaybackState.ACTION_PLAY_PAUSE or PlaybackState.ACTION_PLAY or PlaybackState.ACTION_PAUSE) != 0L) { "Controle de reprodução não suportado" }\n        if (c.playbackState?.state == PlaybackState.STATE_PLAYING)','val playback = c.playbackState ?: error("Estado de reprodução indisponível")\n        check(canToggle(playback)) { "Controle de reprodução não suportado" }\n        if (playback.state == PlaybackState.STATE_PLAYING)')
])
