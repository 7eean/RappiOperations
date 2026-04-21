# 📊 Rappi Operations AI Assistant

Asistente de análisis operativo que permite explorar un dataset con consultas en lenguaje natural, visualizaciones e insights automáticos.  
Todo corriendo de forma local y sin depender de APIs pagas.

---

## 🧠 Qué hace este proyecto

Este proyecto resuelve el caso de **“Sistema de Análisis Inteligente para Operaciones”** con un enfoque simple y práctico:

- Permite hacer preguntas sobre el dataset (tipo chat)
- Responde con datos reales usando pandas
- Genera insights automáticamente
- Incluye visualizaciones para apoyar el análisis

La idea principal fue construir algo que sea:
- fácil de entender
- reproducible
- útil para negocio
- y barato de correr

---

## ⚙️ Enfoque

En lugar de usar un modelo de IA pago, separé el problema en dos partes:

### 1. Interpretación de la consulta
Se hace con reglas, aliases y patrones comunes de negocio  
(ej: “perfect order” → `Perfect Orders`, “México” → `MX`)

### 2. Resolución con datos
Se usa pandas para:
- filtros
- agregaciones
- comparaciones
- tendencias
- cruces entre métricas

Esto permite tener resultados:
- más controlados
- más auditables
- y más confiables

---

## 🚀 Funcionalidades

### 💬 Chat de análisis

Se pueden hacer consultas como:

- Top 5 zonas con mayor Lead Penetration esta semana  
- Comparar Perfect Orders entre Wealthy y Non Wealthy en México  
- Evolución de una métrica en el tiempo  
- Promedios por país  
- Cruces entre métricas (ej: alto Lead Penetration + bajo Perfect Orders)  

---

### 📈 Insights automáticos

El sistema detecta patrones relevantes como:

- cambios bruscos (anomalías)
- deterioros sostenidos
- diferencias contra benchmark
- correlaciones entre métricas
- oportunidades de crecimiento

Cada insight incluye:
- hallazgo
- impacto
- recomendación

---

### 📊 Visualizaciones

Incluye gráficos simples para apoyar el análisis:

- Top zonas por Lead Penetration  
- Perfect Orders por segmento  
- Crecimiento de Orders vs Lead Penetration  
- Tendencias dentro del chat  

---

## 📁 Estructura del proyecto

```bash
rappi_ops_case/
├── app.py
├── data_loader.py
├── query_engine.py
├── insights_engine.py
├── requirements.txt
└── README.md

## 🛠️ Cómo correrlo

```bash
python -m venv .venv

Windows
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
Mac / Linux
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
📂 Dataset

Podés cargar el Excel de dos formas:

subirlo desde la interfaz (sidebar)
o dejarlo en la carpeta del proyecto
🧩 Decisiones técnicas
Por qué Streamlit
rápido para armar una demo funcional
permite combinar chat + tablas + gráficos
corre local sin setup complejo
Por qué no usar un LLM
evita costos
los cálculos son determinísticos
las respuestas son más controladas
es más fácil de explicar en una entrevista
Cómo funciona el “lenguaje natural”

No usa IA generativa. Funciona con:

aliases de métricas
aliases de países
detección de patrones (top, promedio, comparación, tendencia)
heurísticas de negocio
⚠️ Limitaciones
no es un sistema completo tipo text-to-SQL
algunas preguntas abiertas pueden no entenderse
los insights son heurísticos (no causales)
los gráficos son simples a propósito
🔮 Próximos pasos

Si esto evolucionara:

mejorar parsing de consultas
agregar más métricas y cobertura
exportar reportes en PDF
guardar análisis / sesiones
agregar tests de queries
🎯 Demo recomendada
Abrir la app
Hacer preguntas simples → complejas
Mostrar comparaciones
Generar insights
Descargar reporte
🧑‍💻 Autor

Leandro Gomez
Full Stack Developer orientado a AI y automatización

🧠 Nota final

El foco del proyecto no es simular un chatbot con IA, sino mostrar cómo resolver un problema de negocio combinando:

lógica clara
datos
una buena experiencia de uso