# Cómo subir el proyecto a GitHub

Repositorio de este proyecto: <https://github.com/Arnold282003/Proyecto-Business-Inte-bi-ventas>. La carpeta local es
`C:\bi-ventas-powerbi\`. Los pasos de abajo sirven como referencia para repetir la publicación;
para subir cambios nuevos basta con `git add .`, `git commit` y `git push`.

Comandos para **PowerShell** en Windows. Sustituye los textos en MAYÚSCULAS.

## 1. Antes de empezar

* Instala [Git](https://git-scm.com/downloads) y crea una cuenta en GitHub.
* `LICENSE` está a nombre de `Arnold282003`; cámbialo si prefieres tu nombre completo.
* Asegúrate de no tener contraseñas ni archivos `.env` en la carpeta.
* Los CSV pesan en conjunto unos 14 MB, muy por debajo del límite de GitHub (100 MB por archivo).
  `data/novamarket.db` no se sube: `.gitignore` la excluye porque se regenera.

## 2. Configurar tu identidad (solo la primera vez)

```powershell
git config --global user.name "TU NOMBRE"
```

```powershell
git config --global user.email "TU_CORREO"
```

Tu correo queda visible en el historial. Si prefieres ocultarlo, usa la dirección `noreply` que aparece en
GitHub en *Settings > Emails*.

## 3. Crear el repositorio local

Entra en la carpeta del proyecto:

```powershell
cd C:\bi-ventas-powerbi
```

```powershell
git init -b main
```

```powershell
git add .
```

Revisa qué se va a subir:

```powershell
git status
```

```powershell
git commit -m "Proyecto de Business Intelligence con Power BI, Python y SQL"
```

## 4. Crear el repositorio en GitHub y subirlo

En GitHub: **New repository** → nombre `Proyecto-Business-Inte-bi-ventas` → elige público o privado → **no** marques README,
`.gitignore` ni licencia (ya los tienes).

```powershell
git remote add origin https://github.com/Arnold282003/Proyecto-Business-Inte-bi-ventas.git
```

```powershell
git push -u origin main
```

La primera vez se abrirá una ventana para iniciar sesión. GitHub no admite tu contraseña de la cuenta en la
línea de comandos: usa el inicio de sesión del navegador o un token.

Alternativa con [GitHub CLI](https://cli.github.com/), en lugar del paso 4:

```powershell
gh auth login
```

```powershell
gh repo create Proyecto-Business-Inte-bi-ventas --private --source . --push
```

Cambia `--private` por `--public` cuando quieras mostrarlo.

## 5. Cuando cambies el informe

El repositorio ya incluye `powerbi\NovaMarket.pbix` (3 MB) y sus capturas. Si lo modificas, guarda el `.pbix`,
actualiza las capturas de `docs\img\` y sube los cambios. El `.pbix` contiene los datos; aquí son sintéticos.

```powershell
git add .
```

```powershell
git commit -m "Agrega informe de Power BI y capturas"
```

```powershell
git push
```

## 6. Para que luzca como portafolio

* Descripción sugerida: *Dashboard de ventas y rentabilidad: ETL en Python, modelo en estrella, SQL y Power BI.*
* Temas: `power-bi`, `dax`, `sql`, `postgresql`, `python`, `pandas`, `etl`, `business-intelligence`.
* Declara siempre que los datos son sintéticos.
* Antes de presentarlo en una entrevista, ejecuta el proyecto y asegúrate de poder explicar cada decisión.

## Problemas frecuentes

| Mensaje | Solución |
|---|---|
| `remote origin already exists` | `git remote set-url origin URL_CORRECTA` |
| `failed to push some refs` | El repositorio remoto no está vacío. Crea uno vacío o ejecuta `git pull --rebase origin main` y vuelve a subir. |
| `Authentication failed` | Vuelve a iniciar sesión con el navegador o genera un token. |
| `error: unknown switch 'b'` | Git antiguo: `git init` y luego `git branch -M main` tras el primer commit. |
