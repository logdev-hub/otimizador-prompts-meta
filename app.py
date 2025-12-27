import gradio as gr
from main import OtimizadorPrompts
import json

otimizador = OtimizadorPrompts()

def processar_prompt(prompt_original, input_teste):
    """Processa prompt e retorna análise + otimização"""

    # Análise de qualidade
    analise = otimizador.analisar_qualidade(prompt_original)
    analise_texto = f"""
    **Score Total:** {analise['score_total']}/10

    **Métricas:**
    - Clareza: {analise['clareza']}/10
    - Especificidade: {analise['especificidade']}/10
    - Contexto: {analise['contexto']}/10
    - Estrutura: {analise['estrutura']}/10

    **Problemas:** {', '.join(analise['problemas_identificados'])}
    """

    # Otimização
    prompt_otimizado = otimizador.otimizar_prompt(prompt_original)

    # Teste A/B (se input fornecido)
    if input_teste.strip():
        comparacao = otimizador.comparar_ab(prompt_original, prompt_otimizado, input_teste)

        resultado_original = comparacao['original']['resultado']
        resultado_otimizado = comparacao['otimizado']['resultado']

        metricas_comp = f"""
        **Melhoria em Tokens:** {comparacao['melhoria_tokens']:.1f}%

        Original: {comparacao['original']['metricas']['tokens_usados']} tokens
        Otimizado: {comparacao['otimizado']['metricas']['tokens_usados']} tokens
        """

        # Salvar experimento
        otimizador.salvar_experimento(prompt_original, prompt_otimizado, comparacao)

        return analise_texto, prompt_otimizado, resultado_original, resultado_otimizado, metricas_comp

    else:
        return analise_texto, prompt_otimizado, "", "", "Forneça um input de teste para comparação A/B"


# Interface Gradio
with gr.Blocks(title="Otimizador de Prompts", theme=gr.themes.Soft()) as interface:
    gr.Markdown("# 🚀 Otimizador de Prompts - Meta-Prompting System")
    gr.Markdown("*Melhore seus prompts automaticamente com IA*")

    with gr.Row():
        with gr.Column():
            prompt_input = gr.Textbox(
                label="Prompt Original",
                placeholder="Digite seu prompt aqui...",
                lines=5
            )
            input_teste = gr.Textbox(
                label="Input de Teste (opcional para A/B testing)",
                placeholder="Exemplo de input para testar o prompt...",
                lines=3
            )
            btn_processar = gr.Button("⚡ Otimizar Prompt", variant="primary")

        with gr.Column():
            analise_output = gr.Markdown(label="Análise de Qualidade")
            prompt_output = gr.Textbox(label="Prompt Otimizado", lines=10)

    gr.Markdown("## 📊 Comparação A/B")
    with gr.Row():
        resultado_original = gr.Textbox(label="Resultado com Prompt Original", lines=5)
        resultado_otimizado = gr.Textbox(label="Resultado com Prompt Otimizado", lines=5)

    metricas_output = gr.Markdown(label="Métricas de Melhoria")

    btn_processar.click(
        fn=processar_prompt,
        inputs=[prompt_input, input_teste],
        outputs=[analise_output, prompt_output, resultado_original, resultado_otimizado, metricas_output]
    )

    gr.Markdown("---")
    gr.Markdown("**Desenvolvido por:** Leandro Pereira - Especialista em Prompt Engineering")

if __name__ == "__main__":
    interface.launch(share=False)
