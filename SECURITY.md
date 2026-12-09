# Seguridad

## Cómo avisar de un fallo

Si encuentras un problema de seguridad en gitmap, no abras una issue pública.
Usa **Security → Report a vulnerability** en
https://github.com/Lawas-44/gitmap/security para enviarlo en privado.
Intentaré responder en una semana.

## Qué protege gitmap

gitmap está pensado para abrir con tranquilidad repositorios que no son tuyos:

- **Solo lectura**: ejecuta git con `--no-optional-locks` y nunca escribe en el
  repositorio ni en su índice.
- **No ejecuta programas del repositorio**: desactiva los diff externos
  (`--no-ext-diff`), los conversores de texto (`--no-textconv`), la
  verificación de firmas (`--no-show-signature`) y `core.fsmonitor`.
- **Nada se cuela como opción**: las ramas y commits que escribe el usuario se
  pasan tras `--end-of-options` y las rutas como `:(top,literal)`.
- **La pantalla muestra lo que hay**: se eliminan las secuencias de escape de la
  terminal y los caracteres que invierten la dirección del texto
  ("Trojan Source") de mensajes, autores, ramas y nombres de archivo.
- **Sin agotar la memoria**: los diffs se cortan a 2000 líneas y cada línea a
  1000 caracteres.
