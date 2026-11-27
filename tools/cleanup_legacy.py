"""Remove only empty legacy folders after the old WolfLab console has closed."""
from pathlib import Path

root=Path(__file__).resolve().parents[1]
workspace=root.parent.resolve()
legacy=workspace/'RF5-WolfLab-C3-1.0.1'
if (root/'backups/legacy-wolflab.zip').is_file() and legacy.exists():
    if legacy.is_symlink() or not legacy.resolve().is_relative_to(workspace):
        raise SystemExit('No se limpio una ruta fuera del proyecto.')
    entries=list(legacy.rglob('*'))
    # Never delete new user data that may have appeared after the migration.
    if any(p.is_file() or p.is_symlink() for p in entries):
        print('Se conserva la carpeta antigua: contiene archivos nuevos o pendientes.')
    else:
        for p in sorted((p for p in entries if p.is_dir()),key=lambda p:len(p.parts),reverse=True)+[legacy]:
            if not p.resolve().is_relative_to(workspace):
                continue
            try:p.rmdir()
            except OSError:pass
        if legacy.exists():print('La consola anterior sigue usando una carpeta. Cierrala para completar la limpieza.')
