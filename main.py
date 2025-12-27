import os
import json
import sqlite3
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI
from typing import Dict, List, Tuple
import time

load_dotenv()

class OtimizadorPrompts:
    def __init__(self, db_path: str = "historico_prompts.db"):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.db_path = db_path
        self._inicializar_db()

    def _inicializar_db(self):
        """Cria banco de dados para versionamento"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS experimentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                prompt_original TEXT,
                prompt_otimizado TEXT,
                resultado_original TEXT,
                resultado_otimizado TEXT,
                metricas_original TEXT,
                metricas_otimizado TEXT,
                score_melhoria REAL
            )
        ''')
        conn.commit()
        conn.close()

    def analisar_qualidade(self, prompt: str) -> Dict:
        """Analisa a qualidade de um prompt"""

        system_prompt = """Você é um especialista em Prompt Engineering.
Analise a qualidade do prompt fornecido segundo critérios profissionais.

CRITÉRIOS DE AVALIAÇÃO (escala 1-10):
1. CLAREZA: O prompt é claro e sem ambiguidades?
2. ESPECIFICIDADE: Define exatamente o que se espera?
3. CONTEXTO: Fornece contexto suficiente?
4. ESTRUTURA: Está bem organizado?
5. FORMATO: Define o formato de saída desejado?

FORMATO DE RESPOSTA: JSON
"""

        user_prompt = f"""Avalie este prompt:

PROMPT: """{prompt}"""

Retorne JSON com:
{{
    "clareza": 1-10,
    "especificidade": 1-10,
    "contexto": 1-10,
    "estrutura": 1-10,
    "formato": 1-10,
    "score_total": média,
    "problemas_identificados": ["problema1", "problema2"],
    "pontos_fortes": ["ponto1"]
}}
"""

        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            response_format={"type": "json_object"},
            temperature=0.2
        )

        return json.loads(response.choices[0].message.content)

    def otimizar_prompt(self, prompt_original: str) -> str:
        """Reescreve o prompt aplicando melhores práticas"""

        system_prompt = """Você é um especialista em Prompt Engineering de nível avançado.
Sua tarefa é reescrever prompts aplicando as melhores práticas da área.

TÉCNICAS A APLICAR:
1. PERSONA: Definir claramente o papel do assistente
2. DELIMITADORES: Usar aspas triplas, XML tags ou markdown para separar seções
3. INSTRUÇÕES PASSO-A-PASSO: Quebrar tarefas complexas em etapas
4. FEW-SHOT: Incluir exemplos quando apropriado
5. FORMATO: Especificar formato de saída desejado
6. CONSTRAINTS: Adicionar restrições relevantes
7. CHAIN-OF-THOUGHT: Pedir raciocínio passo-a-passo quando necessário

TEMPLATE SUGERIDO:
"""
[PERSONA]
Você é um [papel específico] especializado em [área].

[CONTEXTO]
[Informações de background relevantes]

[TAREFA]
Sua tarefa é [objetivo claro e específico].

[INSTRUÇÕES]
1. [Passo 1]
2. [Passo 2]
...

[FORMATO DE SAÍDA]
Retorne em formato [especificar].

[EXEMPLOS] (se aplicável)
Entrada: ...
Saída esperada: ...

[RESTRIÇÕES]
- [Restrição 1]
- [Restrição 2]
"""

IMPORTANTE: Mantenha o objetivo original, apenas melhore a estrutura e clareza.
"""

        user_prompt = f"""Reescreva este prompt aplicando todas as melhores práticas:

PROMPT ORIGINAL:
"""{prompt_original}"""

Retorne APENAS o prompt otimizado, sem explicações adicionais."""

        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7
        )

        return response.choices[0].message.content

    def testar_prompt(self, prompt: str, input_teste: str) -> Tuple[str, Dict]:
        """Testa um prompt e retorna resultado + métricas"""

        start_time = time.time()

        response = self.client.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": prompt},
                {"role": "user", "content": input_teste}
            ],
            temperature=0.7
        )

        elapsed_time = time.time() - start_time

        resultado = response.choices[0].message.content

        metricas = {
            'tokens_usados': response.usage.total_tokens,
            'tempo_resposta': round(elapsed_time, 2),
            'tamanho_resposta': len(resultado),
            'finish_reason': response.choices[0].finish_reason
        }

        return resultado, metricas

    def comparar_ab(self, prompt_original: str, prompt_otimizado: str, 
                    input_teste: str) -> Dict:
        """Compara resultados de prompt original vs. otimizado"""

        print("\n🧪 Executando teste A/B...")

        print("   [A] Testando prompt original...")
        resultado_a, metricas_a = self.testar_prompt(prompt_original, input_teste)

        print("   [B] Testando prompt otimizado...")
        resultado_b, metricas_b = self.testar_prompt(prompt_otimizado, input_teste)

        # Calcular score de melhoria
        reducao_tokens = (metricas_a['tokens_usados'] - metricas_b['tokens_usados']) / metricas_a['tokens_usados'] * 100

        return {
            'original': {
                'resultado': resultado_a,
                'metricas': metricas_a
            },
            'otimizado': {
                'resultado': resultado_b,
                'metricas': metricas_b
            },
            'melhoria_tokens': round(reducao_tokens, 2),
            'timestamp': datetime.now().isoformat()
        }

    def salvar_experimento(self, prompt_original: str, prompt_otimizado: str,
                          comparacao: Dict):
        """Salva experimento no banco de dados"""

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO experimentos 
            (timestamp, prompt_original, prompt_otimizado, 
             resultado_original, resultado_otimizado,
             metricas_original, metricas_otimizado, score_melhoria)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            comparacao['timestamp'],
            prompt_original,
            prompt_otimizado,
            comparacao['original']['resultado'],
            comparacao['otimizado']['resultado'],
            json.dumps(comparacao['original']['metricas']),
            json.dumps(comparacao['otimizado']['metricas']),
            comparacao['melhoria_tokens']
        ))

        conn.commit()
        conn.close()

        print(f"\n✅ Experimento salvo (ID: {cursor.lastrowid})")

    def listar_experimentos(self, limit: int = 10) -> List[Dict]:
        """Lista experimentos anteriores"""

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            SELECT id, timestamp, score_melhoria
            FROM experimentos
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (limit,))

        resultados = cursor.fetchall()
        conn.close()

        return [
            {
                'id': r[0],
                'timestamp': r[1],
                'melhoria_tokens': r[2]
            }
            for r in resultados
        ]


# CLI
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='Otimizador de Prompts')
    parser.add_argument('--prompt', type=str, help='Prompt a ser otimizado')
    parser.add_argument('--input', type=str, help='Input de teste')
    parser.add_argument('--list', action='store_true', help='Listar experimentos')

    args = parser.parse_args()

    otimizador = OtimizadorPrompts()

    if args.list:
        experimentos = otimizador.listar_experimentos()
        print("\n📊 Últimos Experimentos:")
        for exp in experimentos:
            print(f"   ID {exp['id']}: {exp['timestamp']} (Melhoria: {exp['melhoria_tokens']:.1f}%)")

    elif args.prompt:
        # Analisar qualidade
        print("\n🔍 Analisando qualidade do prompt...")
        analise = otimizador.analisar_qualidade(args.prompt)
        print(json.dumps(analise, indent=2, ensure_ascii=False))

        # Otimizar
        print("\n⚡ Otimizando prompt...")
        prompt_otimizado = otimizador.otimizar_prompt(args.prompt)
        print("\n✨ PROMPT OTIMIZADO:")
        print(prompt_otimizado)

        # Teste A/B (se input fornecido)
        if args.input:
            comparacao = otimizador.comparar_ab(args.prompt, prompt_otimizado, args.input)
            print(f"\n📈 Melhoria em tokens: {comparacao['melhoria_tokens']:.1f}%")

            otimizador.salvar_experimento(args.prompt, prompt_otimizado, comparacao)

    else:
        # Exemplo interativo
        prompt_exemplo = "me ajude a resumir textos"
        input_exemplo = "Resuma: A inteligência artificial está transformando o mundo..."

        print("🚀 DEMONSTRAÇÃO DO OTIMIZADOR")
        print(f"\nPrompt original: '{prompt_exemplo}'")

        analise = otimizador.analisar_qualidade(prompt_exemplo)
        print(f"\nScore de qualidade: {analise['score_total']}/10")

        prompt_otimizado = otimizador.otimizar_prompt(prompt_exemplo)
        print(f"\nPrompt otimizado:\n{prompt_otimizado}")

        comparacao = otimizador.comparar_ab(prompt_exemplo, prompt_otimizado, input_exemplo)
        print(f"\n✅ Melhoria: {comparacao['melhoria_tokens']:.1f}% menos tokens")
