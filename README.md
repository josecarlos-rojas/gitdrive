# 🚀 GitDrive - Sincronizador Avanzado

GitDrive es una aplicación GUI desarrollada en Python que combina la sincronización de archivos con Google Drive y un completo gestor de Git/GitHub, todo en una interfaz que he tratado que sea intuitiva y fácil de usar.
Está pensada principalmente para personas que usen Google Drive y no quieran tener problemas en la sincronización con Git. A su vez tiene funciones de Git que pueden ser útiles para usuarios principantes.

## 📋 Características Principales

### 🔄 Sincronización Inteligente con Google Drive
- **Filtrado automático**: Ignora archivos de código (.py, .ipynb, .R, .Rmd, etc.)
- **Sincronización bidireccional**: Pull (Drive → Local) y Push (Local → Drive)
- **Gestión de carpetas**: Personaliza qué carpetas ignorar
- **Vista previa**: Ve qué archivos se van a sincronizar antes de ejecutar
- **Detección de diferencias**: Compara carpetas y encuentra archivos desactualizados

### ⚡ Gestor Completo de Git/GitHub
- **Configuración inicial**: Init, conectar remotos, crear .gitignore automático
- **Operaciones básicas**: Status, Add+Commit, Pull, Push
- **Gestión de ramas**: Crear, cambiar, mergear, eliminar ramas
- **Historial y cambios**: Logs detallados, ver diferencias, revertir commits
- **Operaciones avanzadas**: Stash, Reset (suave/duro)
- **Limpieza**: Eliminar archivos no rastreados, force push
- **Comandos personalizados**: Ejecuta cualquier comando git

## 🚀 Instalación y uso

### Requisitos
- Python 3.11
- Git instalado en el sistema
- Acceso a Google Drive (carpeta local sincronizada)

### Ejecución
```bash
python gitdrive.py
```
O usar el archivo batch:
```bash
execute_gitdrive.bat
```

## 📁 Estructura de Pestañas

### 🗂️ **Pestaña 1: Google Drive Sync**

#### Configuración
- **Carpeta Google Drive**: Selecciona tu carpeta de Google Drive
- **Carpeta Local**: Selecciona tu carpeta de trabajo local
- **Carpetas ignoradas**: Personaliza qué carpetas adicionales ignorar

#### Direcciones de sincronización
- **PULL (Drive → Local)**: Descarga archivos desde Google Drive
- **PUSH (Local → Drive)**: Sube archivos hacia Google Drive

#### Funciones Disponibles
- 🔄 **Sincronizar Ahora**: Ejecuta la sincronización en la dirección seleccionada
- 🔍 **Verificar Diferencias**: Muestra qué archivos están desactualizados
- 👁️ **Ver Archivos a Sincronizar**: Vista previa de qué se va a procesar

#### Archivos que SE SINCRONIZAN ✅
- Documentos (.doc, .docx, .pdf, .txt)
- Hojas de cálculo (.xlsx, .csv)
- Presentaciones (.ppt, .pptx)
- Imágenes (.png, .jpg, .gif)
- Archivos de datos (.dat, .sav, .dta)
- Otros archivos auxiliares

#### Archivos que SE IGNORAN ❌
- **Código fuente**: .py, .R, .Rmd, .ipynb
- **Web**: .html, .css, .js, .php
- **Configuración**: .json, .yaml, .ini
- **Bases de datos**: .sql, .db, .sqlite
- **Carpetas del sistema**: .git, __pycache__, node_modules
- **Archivos temporales**: .tmp, cache/, dist/

### 🐙 **Pestaña 2: GitHub Sync**

Interfaz completa de Git organizada en categorías con tooltips informativos:

#### 🔧 **Configuración Inicial**
- **Git INIT**: Inicializa repositorio Git
- **Conectar remoto**: Vincula con repositorio GitHub
- **Ver remotos**: Muestra conexiones configuradas
- **Crear .gitignore**: Genera archivo de exclusiones automático

#### ⚙️ **Operaciones Básicas**
- **Git STATUS**: Estado actual del repositorio
- **Git ADD + COMMIT**: Guarda cambios con mensaje (principal + adicional)
- **Git PULL**: Descarga cambios remotos
- **Git PUSH**: Sube cambios locales

#### 🌿 **Gestión de Ramas**
- **Ver ramas**: Lista ramas locales y remotas
- **Nueva rama**: Crea y cambia a nueva rama
- **Cambiar rama**: Alterna entre ramas existentes
- **Merge rama**: Fusiona ramas

#### 📚 **Historial y Cambios**
- **Log (Oneline)**: Historial resumido
- **Log detallado**: Historial completo con detalles
- **Ver cambios**: Diferencias no commiteadas
- **Revertir commit**: Deshace commit específico

#### 🔬 **Operaciones Avanzadas**
- **Git STASH**: Guarda cambios temporalmente
- **Aplicar STASH**: Restaura cambios guardados
- **Reset suave**: Deshace commits manteniendo cambios
- **Reset duro**: ⚠️ Elimina commits y cambios (PELIGROSO)

#### 🧹 **Limpieza**
- **Limpiar archivos**: Elimina archivos no rastreados
- **Eliminar rama**: Borra rama local
- **Forzar PUSH**: ⚠️ Sobrescribe historial remoto (MUY PELIGROSO)

#### 🛠️ **Comandos personalizados**
Campo de texto para ejecutar cualquier comando git con sintaxis completa.

## 💡 Características Especiales

### 🏷️ **Tooltips informativos**
Cada botón de GitHub Sync incluye información detallada al pasar el mouse:
- ❓ **¿Qué hace?** - Descripción de la función
- 🎯 **¿Cuándo usarla?** - Casos de uso recomendados
- ⏰ **¿Cuándo es recomendable?** - Momento ideal
- ⚠️ **¿Qué riesgos tiene?** - Nivel de peligro y consecuencias

### 🧹 **Limpieza de estado**
- Botones "Limpiar" en ambas áreas de estado
- Permite borrar el historial de comandos mostrado

### 💾 **Configuración persistente**
- Guarda automáticamente las rutas configuradas
- Recuerda carpetas ignoradas personalizadas
- Se mantiene entre sesiones

### 🔒 **.gitignore automático**
Genera automáticamente un .gitignore con reglas para:
```gitignore
# Archivos
.Rhistory
.Rprofile
.Rproj.user/
desktop.ini
*.Rproj
*.RData
**/.ipynb_checkpoints/
**/__pycache__/
**/cache/

# Carpetas
data/
rawdata/
resultados/
tests/
docs/
mapas/
revisiones/
figuras/
```

## 🔄 Flujo de trabajo recomendado

### Para proyectos nuevos:
1. **Configurar Google Drive**: Seleccionar carpetas y configurar exclusiones
2. **Inicializar Git**: Git INIT → Crear .gitignore → Conectar Remoto
3. **Primer commit**: ADD + COMMIT con mensaje inicial
4. **Sincronización**: Usar PULL/PUSH según necesidades

### Para trabajo diario:
1. **Antes de trabajar**: Git PULL (sincronizar con equipo)
2. **Durante trabajo**: Git STATUS (verificar cambios)
3. **Al finalizar**: Git ADD + COMMIT → Git PUSH
4. **Sincronizar documentos**: PULL/PUSH con Google Drive según necesidad

## ⚠️ Advertencias Importantes

- **Reset Duro** y **Forzar PUSH** pueden causar pérdida permanente de datos
- Siempre revisar con **Git STATUS** antes de operaciones destructivas
- El **filtrado de archivos** está diseñado para proyectos de análisis de datos
- Hacer **backup** de trabajo importante antes de operaciones de riesgo alto

## 🐛 Solución de problemas

### Error en comandos personalizados
- Verificar que las comillas estén balanceadas
- Usar comillas dobles para mensajes con espacios
- Ejemplo: `commit -m "Mensaje principal" -m "Mensaje detallado"`

### Problemas de Sincronización
- Verificar permisos de carpetas
- Comprobar conexión a Google Drive
- Revisar que Git esté instalado y en PATH

## 📞 Soporte

Para problemas o sugerencias, revisar:
- El área de estado para mensajes de error detallados
- Los tooltips para información sobre cada función
- La configuración de rutas y conexiones remotas

---