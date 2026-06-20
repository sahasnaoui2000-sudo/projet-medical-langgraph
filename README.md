<<<<<<< HEAD
# 🩺 Plateforme Médicale Multi-Agents IA — LangGraph & FastAPI

Bienvenue sur la plateforme médicale multi-agents IA académique. Il s'agit d'un projet universitaire modélisant un système expert d'aide à l'orientation clinique, s'appuyant sur l'orchestration agentique de **LangGraph** (LangChain) et une interface utilisateur moderne de type SaaS médical sous **React Vite**.

> [!IMPORTANT]
> **Rappel de conformité légale et académique :**
> * Ce projet est conçu uniquement à des fins de démonstration académique et universitaire.
> * Le système ne formule **aucun diagnostic médical définitif** et ne remplace en aucun cas un avis professionnel.
> * Toutes les réponses préliminaires restent mesurées et incitent à la prudence.
> * Le rapport final généré comporte obligatoirement la mention légale : **"Ce système ne remplace pas une consultation médicale."**
> * L'étape finale repose sur un contrôle **Human-in-the-Loop** obligatoire (validation par un médecin physique).

---

## 📐 Architecture Multi-Agents du Système

Le système orchestre plusieurs agents et outils à l'aide d'un graphe d'état cyclique dirigé. Les décisions d'aiguillage sont gérées par un agent superviseur central.

```mermaid
graph TD
    START([START]) --> Supervisor[Supervisor Agent]
    
    Supervisor -->|Aiguillage: Pas de synthèse| DiagnosticAgent[Diagnostic Agent]
    Supervisor -->|Aiguillage: Attente signature| PhysicianReview[Physician Review Node]
    Supervisor -->|Aiguillage: Synthèse OK & Signé| ReportAgent[Report Agent]
    Supervisor -->|Aiguillage: Tout complété| END([END])
    
    DiagnosticAgent -->|1. Analyse réponses patient <br> 2. Appels Outils MCP| CallMCP{Serveur MCP}
    CallMCP -->|Outil 1| Urgency[evaluate_urgency_level]
    CallMCP -->|Outil 2| Care[get_interim_care_advice]
    CallMCP -->|Outil 3| Symptom[get_symptom_guidance_advice]
    
    Urgency & Care & Symptom --> MergeMCP[Fusion dans l'état du Graphe]
    MergeMCP --> Supervisor
    
    PhysicianReview -->|Pause / Attente approbation médecin| route_review{Médecin valide?}
    route_review -->|Oui| Supervisor
    route_review -->|Non| END
    
    ReportAgent -->|Rédige Rapport Markdown + PDF| Supervisor
```

### Rôles des Agents
1. **Supervisor Agent :** Analyse l'état global et oriente le workflow. Si la synthèse clinique IA est absente, il aiguille vers le `DiagnosticAgent`. Si le médecin n'a pas validé, il suspend l'exécution au niveau de la passerelle `PhysicianReview`. Une fois la revue validée, il lance le `ReportAgent` puis termine le graphe.
2. **DiagnosticAgent :** Analyse intelligemment les 5 réponses rédigées par le patient. Il consulte les outils du serveur MCP pour catégoriser la sévérité, obtenir des consignes de sécurité adaptées et formuler une synthèse clinique structurée prudente en langue française.
3. **Physician Review (Human-in-the-Loop) :** Point de contrôle obligatoire pour le médecin référent humain. Le graphe est suspendu en attente de sa décision thérapeutique et de sa signature.
4. **ReportAgent :** Rédige un rapport médical final structuré intégrant les analyses des agents, les orientations des outils MCP et la validation légale du clinicien humain.

---

## 🛠️ Stack Technique Obligatoire

* **Backend :** Python 3.11+, FastAPI (documentation Swagger native), LangGraph, LangChain.
* **Persistance :** Base de données SQLite locale (`consultations.db`).
* **Frontend :** React 19, Vite, Tailwind CSS v4, Framer Motion (animations fluides et micro-interactions), Lucide Icons, Axios.
* **MCP (Model Context Protocol) :** Serveur FastMCP autonome s'exécutant sur protocole stdio.

---

## ⚙️ Configuration des LLM (OpenAI + Ollama + Mock)

Le système supporte une architecture multi-providers flexible configurable via des variables d'environnement. Créez un fichier `.env` à la racine ou dans le dossier `backend/` :

```env
# Choix du fournisseur : 'openai', 'ollama' ou 'mock'
MODEL_PROVIDER=mock

# Nom du modèle à utiliser
MODEL_NAME=gpt-4o-mini

# Clé API OpenAI (Requis si MODEL_PROVIDER=openai)
OPENAI_API_KEY=your_openai_api_key_here

# Adresse de votre serveur Ollama local (Requis si MODEL_PROVIDER=ollama)
OLLAMA_BASE_URL=http://localhost:11434

# Forcer l'appel du client MCP stdio depuis le backend
USE_MCP_CLIENT=true
```

> [!TIP]
> **Mode Mock de Secours :** Si aucune clé API n'est fournie ou si vous n'avez pas de modèle Ollama local démarré, le système bascule automatiquement sur le fournisseur **Mock**. Ce dernier simule de manière intelligente et dynamique le diagnostic à l'aide de règles cliniques locales, garantissant le fonctionnement intégral de l'application hors-ligne lors d'une soutenance académique.

---

## 🚀 Guide de Démarrage Rapide

### Option A — Démarrage Local (Windows / VS Code)

#### 1. Lancement du Serveur MCP
Depuis la racine du projet :
```powershell
# Créer et activer l'environnement virtuel
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Installer les dépendances
pip install -r backend/requirements.txt

# Lancer le serveur MCP autonome
python -m mcp_server.server
```

#### 2. Lancement du Backend FastAPI
Dans un autre terminal PowerShell actif (avec `.venv` activé) à la racine :
```powershell
$env:USE_MCP_CLIENT="true"
uvicorn backend.app.api:app --reload --host 127.0.0.1 --port 8000
```
* **Swagger API :** Accédez à `http://127.0.0.1:8000/docs` pour tester directement les routes.

#### 3. Lancement du Frontend React
Dans un troisième terminal (sans environnement virtuel nécessaire) :
```powershell
cd frontend
npm install --legacy-peer-deps
npm run dev
```
* **Application Web :** Ouvrez `http://127.0.0.1:5173` sur votre navigateur.

---

### Option B — Démarrage via Docker Compose (Complet)

Vous pouvez orchestrer l'intégralité du projet (Frontend, Backend, MCP et persistance SQLite) en une seule commande grâce à Docker :

```powershell
docker compose up --build
```

* **Frontend Web :** `http://localhost:5173`
* **FastAPI Swagger :** `http://localhost:8000/docs`

*Note : La configuration `host.docker.internal` est pré-intégrée pour permettre au conteneur backend de dialoguer avec une instance Ollama tournant sur votre machine hôte.*

---

## 🔍 Visualisation dans LangGraph Studio

Le graphe d'état médical est entièrement compatible avec **LangGraph Studio**. Pour le visualiser et l'exécuter pas-à-pas :

1. Installez l'application LangGraph Studio.
2. Ouvrez le dossier racine du projet `d:\projet_agentic`.
3. Le studio lira automatiquement le fichier `langgraph.json` et chargera le graphe `medical_multi_agent_graph`.

Vous pouvez injecter un état de test comme suit :
```json
{
  "consultation_id": "studio-test-01",
  "patient_name": "Sara Patient",
  "patient_age": "25",
  "patient_context": "Démonstration académique",
  "patient_answers": [
    "25",
    "Toux sèche persistante et fatigue",
    "4 jours",
    "Fièvre modérée (38.2°C), pas de gêne respiratoire ni douleur thoracique",
    "Allergie à la pénicilline, pas de traitement en cours"
  ],
  "question_count": 5,
  "review_status": "pending"
}
```

---

## 📋 Scénario de Démonstration de l'Interface Web (SaaS)

1. **Admission :** Remplissez le nom du patient (ex. "Sara Patient"), son âge (ex. "25") et son contexte, puis validez.
2. **Interrogatoire :** Le système affiche la première question. Saisissez votre réponse et appuyez sur Entrée ou cliquez sur Suivant. Répétez pour les 5 questions.
3. **Analyse IA (Thinking screen) :** Une console de diagnostic s'affiche en temps réel, affichant les appels aux outils MCP et le chargement de la synthèse clinique par le LLM.
4. **Validation Clinique (Human-in-the-Loop) :** Vous basculez sur l'écran du Médecin. La synthèse clinique et le niveau d'urgence calculé par le MCP sont affichés à gauche. Saisissez le nom du médecin validateur à droite, indiquez le traitement préconisé et cochez la case de signature.
5. **Rapport Final :** Le rapport médical complet s'affiche en format Markdown professionnel. Cliquez sur le bouton **Exporter PDF** pour télécharger la version imprimable officielle avec son en-tête clinique et son disclaimer légal obligatoire.
6. **Historique :** Vos consultations précédentes restent enregistrées localement dans SQLite. Vous pouvez les charger à nouveau ou les supprimer en cliquant sur l'icône de corbeille.
=======
# projet-medical-langgraph
>>>>>>> 852c991012f77af96420d972a872e645c76b6229
