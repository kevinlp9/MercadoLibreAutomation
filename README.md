# MercadoLibre Test Automation Challenge

## 📋 Descripción

Proyecto de automatización de pruebas para MercadoLibre México, que realiza una búsqueda de "PlayStation 5" con filtros específicos y extrae información de los primeros 5 productos.

## 🎯 Funcionalidades

El test automatizado realiza las siguientes acciones:

1. ✅ Ingresa al sitio web de MercadoLibre
2. ✅ Selecciona México como país
3. ✅ Busca el término "playstation 5"
4. ✅ Filtra por condición "Nuevos"
5. ✅ Ordena por "Mayor a menor precio"
6. ✅ Obtiene el nombre y precio de los primeros 5 productos
7. ✅ Imprime los productos en consola

### 🌟 Características Extra

- ✅ **Reporte HTML**: Genera un reporte detallado de la ejecución con `pytest-html`
- ✅ **Screenshots**: Captura imágenes en cada paso importante del proceso
- ✅ **Buenas prácticas**: 
  - Uso de Page Object Pattern concepts
  - Esperas explícitas e implícitas
  - Manejo de excepciones
  - Código limpio y comentado
  - Estructura modular
  - Múltiples selectores de respaldo para robustez

## 🛠️ Tecnologías Utilizadas

- **Python 3.8+**
- **Selenium WebDriver** - Automatización del navegador
- **Pytest** - Framework de testing
- **pytest-html** - Generación de reportes
- **Chrome WebDriver** - Driver para Google Chrome

## 📦 Requisitos Previos

1. **Python 3.8 o superior** instalado
2. **Google Chrome** instalado
3. **pip** (gestor de paquetes de Python)

## 🚀 Instalación

### 1. Clonar el repositorio

```bash
git clone <tu-repositorio-url>
cd mercadolibre-test-automation
```

### 2. Crear entorno virtual (recomendado)

```bash
# En Windows
python -m venv venv
venv\Scripts\activate

# En macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Verificar instalación de Chrome

Asegúrate de tener Google Chrome instalado. El script descargará automáticamente el ChromeDriver compatible.

## ▶️ Ejecución

### Ejecutar el test

```bash
pytest test_mercadolibre.py -v -s
```

### Ejecutar con reporte HTML

```bash
pytest test_mercadolibre.py -v -s --html=report.html --self-contained-html
```

### Parámetros de ejecución

- `-v`: Modo verbose (muestra más detalles)
- `-s`: Muestra prints en consola
- `--html=report.html`: Genera reporte HTML
- `--self-contained-html`: Reporte HTML autocontenido (con CSS/JS incluido)

## 📊 Resultados

### Consola

Los resultados se imprimen en la consola con el siguiente formato:

```
================================================================================
📦 TOP 5 PLAYSTATION 5 PRODUCTS (NUEVOS - MAYOR A MENOR PRECIO)
================================================================================

Position: 1
Name: Sony Playstation 5 Slim 1tb Standard Color Blanco Y Negro
Price: $ 15,999
--------------------------------------------------------------------------------
Position: 2
Name: Sony PlayStation 5 Digital Edition ...
Price: $ 12,499
--------------------------------------------------------------------------------
...
```

### Screenshots

Las capturas de pantalla se guardan en la carpeta `screenshots/` con nombres descriptivos y timestamp:

- `01_homepage.png` - Página principal de MercadoLibre México
- `02_search_results.png` - Resultados de búsqueda de "playstation 5"
- `03_nuevos_filter.png` - Filtro "Nuevos" aplicado
- `04_sorted_by_price.png` - Ordenado por mayor a menor precio
- `05_final_results.png` - Productos finales extraídos

### Reporte HTML

Un reporte completo se genera en `report.html` que incluye:

- ✅ Estado de la ejecución
- ⏱️ Tiempo de ejecución
- 📝 Logs detallados
- ❌ Errores (si los hay)

## 📁 Estructura del Proyecto

```
mercadolibre-test-automation/
│
├── test_mercadolibre.py      # Script principal de pruebas
├── requirements.txt           # Dependencias del proyecto
├── README.md                  # Este archivo
├── screenshots/               # Carpeta de capturas (se crea automáticamente)
│   ├── 20251103_170206_01_homepage.png
│   ├── 20251103_170211_02_search_results.png
│   └── ...
└── report.html               # Reporte HTML (se genera después de la ejecución)
```

## 🔧 Configuración Avanzada

### Modificar tiempos de espera

En el código, puedes ajustar los timeouts:

```python
self.wait = WebDriverWait(self.driver, 20)  # Espera explícita de 20 segundos
self.driver.implicitly_wait(10)             # Espera implícita de 10 segundos
```

### Ejecutar en modo headless

Para ejecutar sin abrir el navegador, agrega en setup_and_teardown:

```python
chrome_options.add_argument("--headless")
```

## ⚠️ Troubleshooting

### Error: ChromeDriver no encontrado

**Solución**: Instala webdriver-manager:

```bash
pip install webdriver-manager
```

Y actualiza el código para usar webdriver-manager:

```python
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service

service = Service(ChromeDriverManager().install())
self.driver = webdriver.Chrome(service=service, options=chrome_options)
```

### Error: Element not found

**Causa**: MercadoLibre puede cambiar su estructura HTML.

**Solución**: El código ya incluye múltiples selectores de respaldo. Si aún falla, revisa las screenshots en la carpeta `screenshots/` para identificar el problema.

### Error: Timeout

**Causa**: Internet lento o página tarda en cargar.

**Solución**: Aumentar el tiempo de espera en `WebDriverWait(self.driver, 30)`.

### No se encuentran productos

**Causa**: La página puede haber cambiado o los filtros no se aplicaron correctamente.

**Solución**: 
1. Revisa las screenshots para ver qué está mostrando el navegador
2. El test captura una screenshot `debug_no_products.png` cuando esto ocurre
3. Verifica que los filtros se aplicaron correctamente en las screenshots anteriores

