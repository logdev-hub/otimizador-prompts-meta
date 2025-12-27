# Otimizador de Prompts - Meta-Prompting System

## 📋 Descrição
Ferramenta de meta-prompting que recebe prompts mal estruturados e os reescreve aplicando melhores práticas de engenharia de prompt, com versionamento e comparação A/B de resultados.

## 🎯 Objetivo
Demonstrar competências em:
- Meta-prompting e auto-melhoria de instruções
- Conhecimento profundo de técnicas de Prompt Engineering
- Versionamento de experimentos
- Métricas de qualidade de outputs

## 🚀 Funcionalidades
- ✅ Análise de qualidade de prompts
- ✅ Reescrita automática com melhores práticas
- ✅ A/B testing (prompt original vs. otimizado)
- ✅ Métricas (token usage, tempo, coerência)
- ✅ Versionamento estilo Git

## 🛠️ Tecnologias
- Python 3.10+
- OpenAI API
- SQLite (histórico de experimentos)
- Gradio (interface web)
- MLflow (opcional, tracking)

## 📦 Instalação
```bash
pip install -r requirements.txt
```

## 💻 Uso
```bash
# CLI
python main.py --prompt "seu prompt aqui"

# Interface Web
python app.py
```

## 🎓 Técnicas Implementadas
- ✅ Definição de Persona
- ✅ Delimitadores claros
- ✅ Few-Shot Examples
- ✅ Chain-of-Thought
- ✅ Formato de saída estruturado
- ✅ Instruções step-by-step

## 📊 Métricas Avaliadas
- Clareza (1-10)
- Especificidade (1-10)
- Estruturação (1-10)
- Token usage
- Tempo de resposta

## 👨‍💻 Autor
Leandro Pereira - Especialista em Prompt Engineering
