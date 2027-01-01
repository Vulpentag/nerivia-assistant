# Versionado

Nerivia usa [Semantic Versioning (SemVer)](https://semver.org/lang/es/) con el formato:

```text
MAJOR.MINOR.PATCH
```

El proyecto está en etapa inicial, así que lo normal es vivir mucho tiempo en
**`0.x.y`**: la API y el comportamiento pueden cambiar.

## Cómo leer las versiones

- **`0.x.0`**: capacidad importante nueva o cambio considerable. En `0.x`,
  este número también puede absorber cambios incompatibles.
- **`0.x.y`** (`y > 0`): correcciones, mejoras pequeñas, documentación o
  ajustes que no cambian el corazón del proyecto.
- **`1.0.0`**: cuando la forma externa de usar Nerivia sea estable (palabra de
  activación, formato de comandos, configuración, comportamiento básico). No
  significa "perfecto", sino contrato de uso estable.

Sufijos de pre-release:

- **`-alpha.N`**: inestable, muestra dirección; puede romperse y cambiar mucho.
- **`-beta.N`**: funciones principales completas; foco en estabilidad y pulido.
- **`-rc.N`**: candidato a release; solo correcciones críticas.

## Ruta realista

```text
v0.1.0          prototipo reproducible (Linux, wake + comandos básicos)
v0.2.0-alpha.N  memoria/aprendizaje empiezan a integrarse al núcleo
v0.3.0-beta.N   funciones principales completas, foco en estabilidad
v0.3.0-rc.N     candidato; si no hay fallos graves, se promueve
v1.0.0          contrato externo estable
```

> No hace falta planear hasta `v1.0.0` desde ahora. Primero sale `v0.1.0`,
> aunque sea humilde; después el versionado fluye (`v0.1.1`,
> `v0.2.0-alpha.1`, ...).

## Releases en GitHub

1. Crear tags con prefijo `v`: `v0.1.0`, `v0.2.0-alpha.1`, etc.
2. Marcar `alpha`, `beta` y `rc` como **pre-release** en GitHub Releases.
3. En las notas, indicar qué tan estable es y qué puede cambiar (por ejemplo:
   "memoria integrada, pero el formato de almacenamiento puede cambiar en el
   próximo alpha").

## Criterio mínimo por etapa

- **`v0.1.0` (prototipo reproducible):** clonar, instalar y reproducir en
  Linux: wake («Oye Neri»), comandos básicos, ejecución local. No requiere
  memoria/aprendizaje integrado.
- **`v0.2.0-alpha.N`:** memoria/aprendizaje conectándose al núcleo de Blood
  (puede romperse).
- **`v0.3.0-beta.N`:** conjunto principal existe; alcance congelado, se pule.
- **`v1.0.0`:** forma de interactuar estable para que otros puedan depender de
  ella.
