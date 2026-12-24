<p align="center">
  <a href="https://harshithsunku.github.io/learn-jev-end-to-end/">
    <img src="docs/assets/banner.svg" alt="Aprende Jev de principio a fin: arma agentes de IA con un cerebro rápido y uno lento" width="100%">
  </a>
</p>

<p align="center"><a href="README.md">English</a> · <b>Español</b></p>

<p align="center">
  <a href="https://harshithsunku.github.io/learn-jev-end-to-end/"><b>📖 Documentación</b></a> ·
  <a href="#-empieza-en-3-pasos"><b>🚀 Inicio rápido</b></a> ·
  <a href="#-el-curso"><b>🎓 El curso</b></a> ·
  <a href="#-13-cosas-que-vas-a-construir"><b>🛠️ Casos de uso</b></a> ·
  <a href="https://harshithsunku.github.io/learn-jev-end-to-end/benchmarks/"><b>📊 Mediciones</b></a>
</p>

<p align="center">
  <a href="https://harshithsunku.github.io/learn-jev-end-to-end/"><img src="https://img.shields.io/badge/docs-live-0f766e" alt="docs"></a>
  <a href=".github/workflows/ci.yml"><img src="https://github.com/harshithsunku/learn-jev-end-to-end/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-3776ab" alt="python 3.10+">
  <img src="https://img.shields.io/badge/notebooks-12-f97316" alt="12 notebooks">
  <img src="https://img.shields.io/badge/use%20cases-13-14b8a6" alt="13 use cases">
  <img src="https://img.shields.io/badge/one%20key-OpenRouter-6f42c1" alt="one OpenRouter key">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-22c55e" alt="MIT"></a>
  <a href="https://colab.research.google.com/github/harshithsunku/learn-jev-end-to-end/blob/main/01_hello_jev.ipynb"><img src="https://colab.research.google.com/assets/colab-badge.svg" alt="Open in Colab"></a>
</p>

---

**Learn Jev end to end** es un curso gratuito y práctico. En 12 notebooks cortos pasas de *"¿qué es Jev?"* a
construir **13 herramientas de IA reales** con él: un clasificador de correos, un detector de mensajes de
estafa, un buscador de vulnerabilidades en código, un guardia de seguridad para agentes y más. Necesitas
**una sola clave de API**, y correr el curso completo cuesta **menos de $0.20**.

<p align="center">
  <img src="docs/assets/demo.gif" alt="Demo: Jev responde en unos 0.5 s mientras el LLM sigue pensando; se bloquea un mensaje de estafa de peajes; el guardia del agente permite du y deja rm -rf en espera de una persona" width="92%">
  <br><sub>El <a href="app.py">Jev Playground</a>, grabado en vivo (tiempo real): carrera de Jev contra un LLM · escudo contra estafas · guardia del agente.</sub>
</p>

## ⚡ Jev en 30 segundos

La mayoría de las apps de IA usan un solo tipo de modelo: un **LLM**, que *escribe*. Pero casi todo el trabajo
dentro de una app de IA consiste en **decidir**: *¿Este correo es urgente? ¿Este comando es seguro? ¿Qué
herramienta uso? ¿Esta respuesta es correcta?*

**[Jev](https://typesafe.ai/blog/introducing-system-one-models-and-jev)** (de TypeSafe AI) es un modelo hecho
solo para decidir. Le das un texto y una pregunta, y listas las respuestas que puede dar. Él elige una y te
dice qué tan seguro está:

```python
r = jev.system_one(
    "Help! Payouts have failed for 3 days and my team can't get paid.",
    {"team": Choice(instructions="Which team should handle this?",
                    criteria={"billing": "payments, payouts", "technical": "bugs, outages"})},
)
r.choices["team"].choice          # 'billing'
r.choices["team"].probabilities   # {'billing': 0.99, 'technical': 0.01}
```

Eso tarda unos **0.4 segundos** y cuesta unos **$0.00002**. Jev no puede inventar una respuesta que no
listaste, ni puede escribir un ensayo. De eso se trata.

## 🧠 La idea central: un cerebro rápido y uno lento

| | ⚡ **Jev, el cerebro rápido** | 🧠 **LLM, el cerebro lento** |
|---|---|---|
| **Qué hace** | decide: sí/no, elegir una opción, dar un puntaje | escribe, explica, planea, usa herramientas |
| **Velocidad** (nuestra corrida) | **~0.4 s** | ~2.5-3 s |
| **Costo por 1,000 decisiones** (nuestra corrida) | **~$0.02** | de $0.08 (modelo pequeño) a $1.67 (modelo de frontera) |
| **¿Puede inventar cosas?** | no, solo elige entre *tus* respuestas | sí |

**Este curso te enseña a combinarlos.** Jev toma las muchas decisiones pequeñas, el LLM hace las pocas cosas
que necesitan lenguaje y el código común hace cumplir las reglas duras. Vas a conectar Jev a un agente de IA
en cinco puntos:

<p align="center"><img src="docs/assets/fast-slow-loop.svg" alt="El ciclo del agente con cinco puntos de decisión de Jev: enrutador, Jev como herramienta, guardia, control de terminado y juez" width="92%"></p>

## 🚀 Empieza en 3 pasos

> ☁️ **¿Sin instalar nada?** Haz clic en cualquier botón **Open in Colab** de [la tabla del curso](#-el-curso).
> Agrega tu clave de OpenRouter como un secreto de Colab llamado `OPENROUTER_API_KEY` (el icono de llave a la
> izquierda), o pégala cuando te la pida, y ejecuta todas las celdas. La primera descarga los datos y los SDK.

**1. Consigue una [clave de OpenRouter](https://openrouter.ai/keys).** Sirve para Jev y para el LLM.

**2. Clona e instala:**

```bash
git clone https://github.com/harshithsunku/learn-jev-end-to-end.git
cd learn-jev-end-to-end
./setup.sh                       # Windows: .\setup.ps1
```

**3. Pega tu clave en `.env`, compruébala y abre el primer notebook:**

```bash
uv run python scripts/doctor.py  # checks the LLM, tool calling and Jev
uv run jupyter lab               # open 01_hello_jev.ipynb
```

```text
OK   LLM chat completion                  1169 ms  'pong'
OK   LLM tool calling                      842 ms  get_time({"city":"Paris"})
OK   Jev System One (typesafe)             447 ms  model=typesafe/jev-1.13-20260917  is_scam=0.97  kind=phishing
```

> 💡 **¿Aún no tienes acceso a Jev?** Agrega `JEV_BACKEND=adapter` a `.env`. Tu LLM responde entonces las mismas
> preguntas, y todos los notebooks menos el de la medición siguen funcionando (lo probamos). [Más información](https://harshithsunku.github.io/learn-jev-end-to-end/guides/no-jev-access/)

## 🎓 El curso

Cada notebook corre en cerca de un minuto, se verifica contra datos etiquetados e imprime cuánto costó. Están
guardados **con salidas reales**, así que puedes leerlos en GitHub o en el
[sitio de documentación](https://harshithsunku.github.io/learn-jev-end-to-end/course/) antes de ejecutar algo.

**Elige una ruta:** ⏱️ *15 min*: 01 → 02 · 🕐 *1 hora*: 01 → 03 → 04 → 07 · 🏆 *fin de semana*: los 12

| # | Lección | Qué aprendes | Qué construyes | Ejecútalo |
|:-:|---|---|---|:-:|
| 01 | [Hola, Jev](01_hello_jev.ipynb) | los tres tipos de pregunta, varias preguntas en una llamada | tus primeras llamadas a Jev, frente a frente con un LLM | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/harshithsunku/learn-jev-end-to-end/blob/main/01_hello_jev.ipynb) |
| 02 | [Jev contra los LLM](02_jev_vs_llm.ipynb) | precisión, velocidad, costo, calibración y los límites de Jev | una medición justa y un gráfico | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/harshithsunku/learn-jev-end-to-end/blob/main/02_jev_vs_llm.ipynb) |
| 03 | [El ciclo del agente + Jev](03_agent_loop_with_jev.ipynb) | los 5 lugares donde encaja Jev en un agente | un agente que se niega a cortar un enlace central de la red | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/harshithsunku/learn-jev-end-to-end/blob/main/03_agent_loop_with_jev.ipynb) |
| 04 | [Clasificador de correos](04_email_triage_job.ipynb) | decisiones por lotes, enrutar según la confianza | una tarea programada que clasifica tu bandeja de entrada | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/harshithsunku/learn-jev-end-to-end/blob/main/04_email_triage_job.ipynb) |
| 05 | [Escudo contra estafas por SMS](05_sms_scam_shield.ipynb) | combinar reglas en código con Jev | un verificador de mensajes de estafa para tu familia | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/harshithsunku/learn-jev-end-to-end/blob/main/05_sms_scam_shield.ipynb) |
| 06 | [Buscador de vulnerabilidades](06_code_vuln_hunter.ipynb) | mapear con Jev, reducir con el LLM | un escáner que encontró 9/9 fallas plantadas | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/harshithsunku/learn-jev-end-to-end/blob/main/06_code_vuln_hunter.ipynb) |
| 07 | [Barandas de seguridad](07_auto_mode_guardrails.ipynb) | guardias de acciones, aprobación humana, escudos contra inyección de prompts | un agente de terminal al que no pueden engañar para filtrar datos | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/harshithsunku/learn-jev-end-to-end/blob/main/07_auto_mode_guardrails.ipynb) |
| 08 | [Enrutador de modelos y herramientas](08_model_and_tool_router.ipynb) | elegir el modelo más barato y las herramientas correctas | un enrutador que baja el costo cerca de la mitad | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/harshithsunku/learn-jev-end-to-end/blob/main/08_model_and_tool_router.ipynb) |
| 09 | [Revisión de logs de guardia](09_oncall_log_triage.ipynb) | contar en código, juzgar con Jev | un resumen del incidente a partir de logs crudos | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/harshithsunku/learn-jev-end-to-end/blob/main/09_oncall_log_triage.ipynb) |
| 10 | [Relevancia y citas en RAG](10_rag_relevance_and_citations.ipynb) | filtrar fuentes, comprobar citas | un bot de documentación que dice "no lo sé" | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/harshithsunku/learn-jev-end-to-end/blob/main/10_rag_relevance_and_citations.ipynb) |
| 11 | [Jev como juez](11_jev_as_judge_and_evals.ipynb) | calificar respuestas, controles de evaluación en CI | un conjunto de evaluaciones tan barato que corre en cada PR | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/harshithsunku/learn-jev-end-to-end/blob/main/11_jev_as_judge_and_evals.ipynb) |
| 12 | [Proyecto final: copiloto de operaciones](12_capstone_ops_copilot.ipynb) | todo junto | un copiloto que enruta 25 elementos mezclados en ~9 s | [![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/harshithsunku/learn-jev-end-to-end/blob/main/12_capstone_ops_copilot.ipynb) |

## 🛠️ 13 cosas que vas a construir

| | Caso de uso | Jev decide | El LLM hace | Resultado (nuestra corrida) |
|:-:|---|---|---|---|
| 📧 | **Clasificador de correos** | categoría, ¿necesita respuesta?, urgencia | redacta respuestas solo donde hacen falta | 40 correos en 2.4 s, 92% de acierto |
| 📱 | **Escudo contra estafas por SMS** | ¿es estafa?, cuál, cuánta presión ejerce | explica las señales de alerta en palabras simples | 20/20 estafas detectadas, 0 mensajes reales bloqueados |
| 🐛 | **Buscador de vulnerabilidades** | tipo de vulnerabilidad, ¿de verdad se puede explotar? | escribe el arreglo, solo del código marcado | 9/9 fallas, 0 falsas alarmas |
| 🛡️ | **Guardia de seguridad del agente** | permitir / preguntar a una persona / bloquear | el trabajo normal del agente | 14/14 decisiones correctas |
| 🕵️ | **Escudo contra inyección de prompts** | ¿este texto intenta darle instrucciones a la IA? | nunca ve el contenido en cuarentena | ataque oculto detectado (P=0.99) |
| 🔀 | **Enrutador de modelos** | ¿modelo rápido o potente? | responde con el modelo elegido | 14/14 correctas, 47% más barato |
| 🧰 | **Selector de herramientas** | ¿cuáles 5 de 48 herramientas importan? | llama herramientas de la lista corta | 10/10 herramienta correcta, 90% menos tokens |
| 🚨 | **Revisión de logs de guardia** | gravedad, impacto, seguridad, nivel SEV | encuentra la causa raíz | 162 líneas de log → causa raíz |
| 📚 | **Filtro de relevancia en RAG** | ¿este pasaje ayuda? | responde solo con los pasajes buenos | dice "no lo sé" cuando debe |
| 🔎 | **Verificador de citas** | ¿la fuente respalda esta afirmación? | reescribe las respuestas sin respaldo | cita falsa detectada (P=0.02) |
| ⚖️ | **Juez de respuestas y evaluaciones en CI** | ¿esta respuesta es correcta? | nada | 20/20 coincidencias con las etiquetas |
| ✅ | **Control de "¿ya terminé?"** | ¿respondió todas las partes? | sigue trabajando hasta lograrlo | 8/8 correctas |
| 🤖 | **Copiloto de operaciones** | ¿qué área?, ¿urgente?, ¿necesita una persona? | las áreas hacen el trabajo | 24/25 enrutados bien |

Cada uno está explicado en palabras simples en la [página de casos de uso](https://harshithsunku.github.io/learn-jev-end-to-end/use-cases/).

## 📊 Resultados reales

Las mismas preguntas sobre los mismos datos etiquetados, hechas a Jev, a un LLM pequeño y a un LLM de frontera
([notebook 02](02_jev_vs_llm.ipynb)):

<img src="docs/assets/jev-vs-llm.png" alt="Jev frente a un LLM pequeño y uno de frontera: precisión, latencia y costo" width="100%">

En la tarea más difícil, con 8 opciones, **Jev igualó la precisión del modelo de frontera (92%) y fue 7 veces más
rápido y 88 veces más barato.** En la tarea fácil los tres acertaron cerca del 98-100%, y los LLM mostraron un poco
más de confianza. Los resultados por clase también están en el notebook: con solo 5 correos por clase, "personal"
fue la más débil para los tres modelos.
[Medición completa, incluido dónde les fue mejor a los LLM →](https://harshithsunku.github.io/learn-jev-end-to-end/benchmarks/)

**Nuevo: Jev 1.16 frente a 1.14 y 1.13.** El primer Jev con soporte a largo plazo de TypeSafe salió el 16 de
diciembre de 2026. [`scripts/bench_jev_versions.py`](scripts/bench_jev_versions.py) corre la misma prueba en cada
versión y muestra qué respuestas cambiaron. En nuestra corrida, la 1.16 mantuvo la precisión de la 1.13, corrigió el
único texto dudoso en el que fallaba, no dañó nada y tuvo un puntaje de Brier 4 veces mejor. [Resultados por versión →](https://harshithsunku.github.io/learn-jev-end-to-end/benchmarks/#jev-versions-113-vs-114-vs-116)

## 🧩 También incluye

- **Un entorno web de pruebas** ([`app.py`](app.py)): prueba cada caso de uso en tu navegador con `uv run --extra ui python app.py`.
- **Una tarea de correo real** ([`jobs/email_triage.py`](jobs/email_triage.py)): prográmala sobre tu bandeja de entrada. Es de solo lectura y nunca envía correos.
- **Un diagnóstico de la instalación** ([`scripts/doctor.py`](scripts/doctor.py)): te dice exactamente qué está mal si algo no funciona.
- **Una comparación de versiones de Jev** ([`scripts/bench_jev_versions.py`](scripts/bench_jev_versions.py)): comprueba si una versión nueva de Jev es mejor con tus datos antes de actualizar.
- **Un sitio de documentación** ([harshithsunku.github.io/learn-jev-end-to-end](https://harshithsunku.github.io/learn-jev-end-to-end/)) con conceptos, guías, una hoja de referencia rápida y los 12 notebooks.

## ❓ Preguntas frecuentes

<details>
<summary><b>¿Necesito saber de machine learning?</b></summary>
<br>No. Si puedes leer Python y ejecutar un notebook de Jupyter, puedes tomar este curso. No hay que entrenar modelos ni tener GPU.
</details>

<details>
<summary><b>¿Necesito una cuenta de TypeSafe?</b></summary>
<br>No. Una clave de OpenRouter sirve para Jev y para el LLM. También funciona una clave directa de TypeSafe (mira la <a href="https://harshithsunku.github.io/learn-jev-end-to-end/reference/configuration/">página de configuración</a>).
</details>

<details>
<summary><b>¿Cuánto cuesta?</b></summary>
<br>Unos $0.17 por correr los 12 notebooks. La mayor parte es el modelo de frontera de la medición. Una decisión de Jev cuesta unos $0.00002.
</details>

<details>
<summary><b>¿Es seguro ejecutarlo?</b></summary>
<br>Sí. Todas las herramientas son de solo lectura, están aisladas o son simulacros. Nada ejecuta comandos de terminal ni envía correos. La "app vulnerable" se analiza, nunca se ejecuta.
</details>

<details>
<summary><b>¿Puedo usar mis propios datos?</b></summary>
<br>Sí, y deberías. Cada caso de uso son datos y preguntas, así que cambias los dos. Mira <a href="https://harshithsunku.github.io/learn-jev-end-to-end/guides/your-own-data/">Usa tus propios datos</a>.
</details>

<details>
<summary><b>¿Cuándo no debería usar Jev?</b></summary>
<br>Para escribir, contar, hacer cuentas con fechas o como tu único control de seguridad. El curso deja eso en código o con el LLM. Mira <a href="https://harshithsunku.github.io/learn-jev-end-to-end/learn/when-not-to-use-jev/">Cuándo no usar Jev</a>.
</details>

## 📁 Qué hay adentro

```text
01_hello_jev.ipynb … 12_capstone_ops_copilot.ipynb    the course, with real outputs
app.py                  web playground (Gradio)
jobs/email_triage.py    scheduled email triage job (read-only IMAP)
scripts/doctor.py       "is my setup working?"
scripts/bench_jev_versions.py   old Jev vs new Jev, same harness
data/                   labeled sample data: emails, texts, tickets, logs, docs, a toy vulnerable app
docs/                   the docs site (MkDocs Material), published to GitHub Pages
```

## 🤝 Cómo contribuir

Los casos de uso nuevos, las correcciones y las traducciones son bienvenidos. Mira [CONTRIBUTING.md](CONTRIBUTING.md)
o elige uno de los [issues para empezar](https://github.com/harshithsunku/learn-jev-end-to-end/labels/good%20first%20issue).
Este curso es la continuación de [build-your-first-ai-agent](https://github.com/harshithsunku/build-your-first-ai-agent),
que construye el ciclo del agente que reutilizan todos estos notebooks.

**Si te sirvió, dale una ⭐ al repositorio** para que otros lo encuentren.

## 📚 Para aprender más

[TypeSafe: Introducing System One models and Jev](https://typesafe.ai/blog/introducing-system-one-models-and-jev) ·
[LangChain: Building a harness with Jev](https://www.langchain.com/blog/building-a-harness-with-jev) ·
[TypeSafe docs](https://docs.typesafe.ai/introduction/quickstart) ·
[Jev on OpenRouter](https://openrouter.ai/docs/guides/community/typesafe-sdk)

---

<sub>Licencia MIT. Es un curso independiente de la comunidad, sin relación con TypeSafe AI, OpenRouter ni OpenAI.
Hecho con ayuda de IA: buena parte del código y del texto se escribió con Claude Code (el agente de programación de
Anthropic) y la revisó el mantenedor. Cada cifra sale de una corrida real que está en el repositorio (2026-09-23), y
las tuyas van a variar. Ejecuta el notebook 02 para ver las tuyas. Esta traducción también se escribió con Claude Code.</sub>
