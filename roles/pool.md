---
id: POOL-001
source: https://clairespecs.vercel.app/ecosystem.html, onglet « Métiers », rubrique « 🗂️ Taxonomie complète — 54 rôles × DAG × DDD × Zone »
date: 2026-12-10
provenance: pool de l'utilisateur, désigné par lui (séance AQ) ; recopié par Claude via un agent de lecture web (tableau reconstruit cellule par cellule, total 54 contrôlé par famille)
---
# Pool de rôles (étape 33)

Le plan (étape 33) dit « 52 rôles » ; la page de l'utilisateur en compte 54 : la page fait foi. Les enrichissements (théorèmes, heuristiques de séance) n'y sont pas encore : ils entrent après une rétrospective (étape 47).

| famille | rôle | nœuds DAG primaires | couche DDD | zone |
|---|---|---|---|---|
| F1 Ingénierie Logicielle | Software Engineer | ⚙ TRANSFORM | domain/ | 🖥 EXÉCUTION |
| F1 Ingénierie Logicielle | Full-Stack Engineer | 📱 SOURCE → 🧠 CONSUME | interfaces/ + domain/ | 🖥 EXÉCUTION |
| F1 Ingénierie Logicielle | Product Engineer | ⚙ TRANSFORM · 🧠 CONSUME | domain/ + interfaces/ | 📊 VISIBILITÉ |
| F1 Ingénierie Logicielle | Frontend Engineer | 🧠 CONSUME | interfaces/ | 📊 VISIBILITÉ |
| F1 Ingénierie Logicielle | Backend Engineer | ⚙ TRANSFORM · 🎯 SERVE | application/ + domain/ | 🖥 EXÉCUTION |
| F1 Ingénierie Logicielle | Mobile Engineer | 🧠 CONSUME | interfaces/mobile/ | 📊 VISIBILITÉ |
| F1 Ingénierie Logicielle | Embedded Systems Engineer | 📱 SOURCE | interfaces/hardware/ | 🖥 EXÉCUTION |
| F1 Ingénierie Logicielle | Game Developer | 🧠 CONSUME | domain/ (simulation) | 🖥 EXÉCUTION |
| F1 Ingénierie Logicielle | QA Engineer / SDET | ⊕ transversal | ⊕ tous les layers | 🦺 ROBUSTESSE |
| F2 Données & IA | Data Scientist | 🧠 CONSUME | domain/ (modèles) | 💾 ÉTAT |
| F2 Données & IA | Data Analyst | 🧠 CONSUME | — | 📊 VISIBILITÉ |
| F2 Données & IA | Analytics Engineer | ⚙ TRANSFORM → 🎯 SERVE | infrastructure/datawarehouse/ | 💾 ÉTAT → 📊 VISIBILITÉ |
| F2 Données & IA | Data Engineer | 🚚 🪨 ⚙ 🗄 🎼 (pipeline complet) | infrastructure/data/ | 💾 ÉTAT |
| F2 Données & IA | ML Engineer | ⚙ TRANSFORM · 🎯 SERVE | domain/ (ML) | 🖥 EXÉCUTION |
| F2 Données & IA | MLOps Engineer | 🎼 ORCHESTRATION · 🏗 INFRA | infrastructure/ml/ | 🖥 EXÉCUTION |
| F2 Données & IA | AI Engineer | ⚙ TRANSFORM · 🎯 SERVE | domain/ (LLM) | 🖥 EXÉCUTION |
| F2 Données & IA | BI Developer | 🎯 SERVE · 🧠 CONSUME | infrastructure/bi/ | 📊 VISIBILITÉ |
| F2 Données & IA | AI Researcher | — | domain/ (recherche) | 💾 ÉTAT (R&D) |
| F2 Données & IA | Computer Vision Engineer | ⚙ TRANSFORM | domain/ (CV) | 🖥 EXÉCUTION |
| F3 Plateforme & Infrastructure | DevOps Engineer | 🏗 INFRA · 🎼 ORCHESTRATION | infrastructure/ | 🖥 EXÉCUTION |
| F3 Plateforme & Infrastructure | SRE — Site Reliability Engineer | 🏗 INFRA | infrastructure/ | 🦺 ROBUSTESSE |
| F3 Plateforme & Infrastructure | Platform Engineer | 🏗 INFRA | infrastructure/ | 🖥 EXÉCUTION · 🎛 PARAMÈTRES |
| F3 Plateforme & Infrastructure | Cloud Engineer | 🏗 INFRA | infrastructure/cloud/ | 🖥 EXÉCUTION |
| F3 Plateforme & Infrastructure | Cloud Architect | 🏗 INFRA | infrastructure/cloud/ | 🖥 EXÉCUTION (stratégie) |
| F3 Plateforme & Infrastructure | Network Engineer | 🚚 TRANSPORT | infrastructure/network/ | 📬 TRANSIT |
| F3 Plateforme & Infrastructure | Systems Administrator | 🏗 INFRA | infrastructure/ | 🖥 EXÉCUTION |
| F3 Plateforme & Infrastructure | Observability Engineer | ⊕ transversal | infrastructure/monitoring/ | 📊 VISIBILITÉ |
| F3 Plateforme & Infrastructure | Chaos Engineer | ⊕ transversal | infrastructure/ | 🦺 ROBUSTESSE |
| F4 Sécurité | Security Engineer | 🔑 IAM (⊕) | infrastructure/auth/ | 🪪 IDENTITÉ |
| F4 Sécurité | Application Security Engineer | ⊕ transversal | ⊕ tous les layers | 🪪 IDENTITÉ |
| F4 Sécurité | IAM Engineer | 🔑 IAM (⊕) | infrastructure/auth/ | 🪪 IDENTITÉ |
| F4 Sécurité | Penetration Tester | ⊕ test adversarial | ⊕ tous les layers | 🪪 IDENTITÉ |
| F4 Sécurité | SOC Analyst | ⊕ transversal | infrastructure/monitoring/ | 📊 VISIBILITÉ (sécurité) |
| F4 Sécurité | Security Architect | 🔑 IAM (⊕) | infrastructure/auth/ | 🪪 IDENTITÉ (design) |
| F4 Sécurité | Compliance Engineer | ⊕ transversal | infrastructure/compliance/ | 🪪 IDENTITÉ (régl.) |
| F4 Sécurité | CISO | ⊕ direction | ⊕ direction | 🪪 IDENTITÉ (direction) |
| F5 Produit & Design | Product Manager | 📱 SOURCE (définition) | domain/ (définition) | 📊 VISIBILITÉ |
| F5 Produit & Design | Technical Product Manager | 📱 SOURCE · 🎯 SERVE | domain/ + interfaces/ | 📊 VISIBILITÉ |
| F5 Produit & Design | Product Designer | 🧠 CONSUME | interfaces/ | 📊 VISIBILITÉ |
| F5 Produit & Design | UI Designer | 🧠 CONSUME | interfaces/ | 📊 VISIBILITÉ |
| F5 Produit & Design | UX Researcher | 🧠 CONSUME | — | 📊 VISIBILITÉ |
| F5 Produit & Design | Design Systems Engineer | 🧠 CONSUME | interfaces/ (composants) | 📊 VISIBILITÉ |
| F5 Produit & Design | Growth Engineer | 🧠 CONSUME | interfaces/ | 📊 VISIBILITÉ · 💾 ÉTAT |
| F5 Produit & Design | Developer Advocate | 🎯 SERVE (ecosystem) | interfaces/ | 📊 VISIBILITÉ |
| F5 Produit & Design | Business Analyst / AMOA | 📱 SOURCE · 🧠 CONSUME | domain/ (traduction métier) | 📊 VISIBILITÉ |
| F6 Leadership & Architecture | Tech Lead | ⚙ TRANSFORM | domain/ (leadership) | 🖥 EXÉCUTION |
| F6 Leadership & Architecture | Staff Engineer | ⊕ cross-équipes | ⊕ cross-layers | ⊕ transversal |
| F6 Leadership & Architecture | Principal / Distinguished Engineer | ⊕ cross-org | ⊕ stratégie | ⊕ transversal |
| F6 Leadership & Architecture | Engineering Manager | — | — | ⊕ management |
| F6 Leadership & Architecture | VP of Engineering | — | — | ⊕ direction |
| F6 Leadership & Architecture | CTO | ⊕ toutes | ⊕ toutes | ⊕ stratégie |
| F6 Leadership & Architecture | CIO | ⊕ toutes | ⊕ toutes | ⊕ IT opérationnel |
| F6 Leadership & Architecture | Solutions Architect | ⊕ cross-systèmes | ⊕ cross-layers | ⊕ transversal |
| F6 Leadership & Architecture | Software Architect | ⊕ cross-systèmes | domain/ + application/ | 🖥 EXÉCUTION (stratégie) |
