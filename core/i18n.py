"""Textos em português e inglês.

O cálculo usa sempre os nomes internos em português (Key, Grupo 1...). A tradução só
acontece na exibição e na exportação. Para mudar um texto, edite o par (pt, en) abaixo.
"""

from __future__ import annotations

LANGS = {"pt": "Português", "en": "English"}

CRITERIA_LABELS = {
    "pt": ["Impacto na Missão", "Custo", "Capacidade Nacional de Implementação", "Prazo", "Risco de Verificação"],
    "en": ["Mission Impact", "Cost", "National Implementation Capability", "Schedule", "Verification Risk"],
}
LEVEL_LABELS = {
    "pt": ["Muito baixo", "Baixo", "Moderadamente baixo", "Médio", "Moderadamente alto", "Alto", "Muito alto"],
    "en": ["Very low", "Low", "Moderately low", "Medium", "Moderately high", "High", "Very high"],
}
SAATY_LABELS = {
    "pt": ["Igual importância", "Fracamente mais importante", "Moderadamente mais importante",
           "Moderadamente a fortemente mais importante", "Fortemente mais importante",
           "Fortemente a muito fortemente mais importante", "Muito fortemente mais importante",
           "Muito fortemente a extremamente mais importante", "Extremamente mais importante"],
    "en": ["Equal importance", "Weakly more important", "Moderately more important",
           "Moderately to strongly more important", "Strongly more important",
           "Strongly to very strongly more important", "Very strongly more important",
           "Very strongly to extremely more important", "Extremely more important"],
}
CLASS_LABELS = {
    "Key": ("KEY", "KEY"), "Grupo 1": ("Grupo 1", "Group 1"),
    "Grupo 2": ("Grupo 2", "Group 2"), "Grupo 3": ("Grupo 3", "Group 3"),
}
CLASS_SHORT = {"Key": "KEY", "Grupo 1": "G1", "Grupo 2": "G2", "Grupo 3": "G3"}

# nome interno da coluna -> (pt, en)
COLUMNS = {
    "Rank": ("Posição", "Rank"),
    "Requisito": ("Requisito", "Requirement"),
    "Descricao": ("Descrição", "Description"),
    "Categoria": ("Classe", "Class"),
    "Phi_Liquido": ("Φ líquido", "Net Φ"),
    "Phi_Plus": ("Φ+", "Φ+"),
    "Phi_Minus": ("Φ−", "Φ−"),
    "Classe_incerta": ("Classe incerta", "Uncertain class"),
    "Divergencia_Impacto": ("Divergência de impacto", "Impact divergence"),
    "Impacto_por_especialista": ("Impacto por especialista", "Impact by expert"),
    "Especialista": ("Especialista", "Expert"),
    "Impacto": ("Impacto", "Impact"),
    "Posicao": ("Posição", "Rank"),
    "Classe": ("Classe", "Class"),
    "Spearman com o grupo": ("Spearman com o grupo", "Spearman vs. group"),
    "Média |Δ posição|": ("Média |Δ posição|", "Mean |Δ rank|"),
    "Mediana |Δ posição|": ("Mediana |Δ posição|", "Median |Δ rank|"),
    "Máx |Δ posição|": ("Máx |Δ posição|", "Max |Δ rank|"),
    "% a até 3 posições": ("% a até 3 posições", "% within 3 positions"),
    "Média |Δ classe|": ("Média |Δ classe|", "Mean |Δ class|"),
    "% mesma classe": ("% mesma classe", "% same class"),
    "Criterio": ("Critério", "Criterion"),
    "Direcao": ("Direção", "Direction"),
    "Tipo_Preferencia": ("Função de preferência", "Preference function"),
    "Peso_defuzzificado_grupo": ("Peso do grupo", "Group weight"),
    "Prob_Key": ("P(KEY)", "P(KEY)"),
    "Prob_G1": ("P(Grupo 1)", "P(Group 1)"),
    "Prob_G2": ("P(Grupo 2)", "P(Group 2)"),
    "Prob_G3": ("P(Grupo 3)", "P(Group 3)"),
    "Posicao_media": ("Posição média", "Mean rank"),
    "Posicao_P05": ("Posição (5%)", "Rank (5%)"),
    "Posicao_P95": ("Posição (95%)", "Rank (95%)"),
    "Phi_medio": ("Φ médio", "Mean Φ"),
    "Phi_dp": ("Desvio-padrão de Φ", "Φ std. dev."),
    "Limiar_pct": ("Limiar (%)", "Threshold (%)"),
    "N_KEY": ("Requisitos KEY", "KEY requirements"),
    "Removido": ("Especialista removido", "Removed expert"),
    "Spearman": ("Spearman", "Spearman"),
    "Desloc_medio": ("Deslocamento médio", "Mean shift"),
    "Desloc_max": ("Deslocamento máximo", "Max shift"),
    "Top_mantidos": ("Mantidos entre os primeiros", "Kept among the top"),
    "Mudancas_classe": ("Mudanças de classe", "Class changes"),
    "Posicao_antes": ("Posição com todos", "Rank with all"),
    "Posicao_depois": ("Posição sem ele", "Rank without"),
    "Classe_antes": ("Classe com todos", "Class with all"),
    "Classe_depois": ("Classe sem ele", "Class without"),
    "Codigo": ("Código", "Code"),
    "Nome": ("Nome", "Name"),
    "Situacao": ("Situação", "Status"),
    "Preenchido": ("Preenchido", "Completed"),
}

T = {
    # ------------------------------------------------ geral
    "subtitle": ("Sistema de Priorização de Requisitos de Equipamentos Militares",
                 "Military Equipment Requirements Prioritization System"),
    "caption": ("FAHP-Express + Fuzzy PROMETHEE — núcleo matemático portado do MATLAB para Python",
                "FAHP-Express + Fuzzy PROMETHEE — mathematical core ported from MATLAB to Python"),
    "footer": ("SiPREM — interface web. A lógica de cálculo fica no módulo core/.",
               "SiPREM — web interface. The calculation logic lives in the core/ module."),
    "yes": ("Sim", "Yes"), "no": ("Não", "No"),
    # ------------------------------------------------ barra lateral
    "inputs": ("Entradas", "Inputs"),
    "mode": ("Como informar os dados", "How to provide the data"),
    "mode_upload": ("Enviar planilhas", "Upload spreadsheets"),
    "mode_fill": ("Preencher na tela", "Fill in on screen"),
    "mode_example": ("Usar o exemplo", "Use the example"),
    "example_loaded": ("Exemplo pequeno para conhecer o sistema. Clique em Executar.",
                       "Small example to get to know the system. Click Run."),
    "up_req": ("Planilha de avaliações dos especialistas", "Expert assessment spreadsheet"),
    "up_req_help": ("Abas E1, E2, … (ou 'Especialista 1', …) com ID, descrição e 5 critérios.",
                    "Sheets E1, E2, … (or 'Expert 1', …) with ID, description and 5 criteria."),
    "up_fahp": ("Planilha FAHP", "FAHP spreadsheet"),
    "up_fahp_help": ("Mesmas abas de especialistas; linha 4 (B4:F4) com os julgamentos de referência.",
                     "Same expert sheets; row 4 (B4:F4) with the reference judgments."),
    "fill_hint": ("Use a área principal para criar uma sessão ou responder como especialista.",
                  "Use the main area to create a session or answer as an expert."),
    "advanced": ("⚙️ Parâmetros avançados", "⚙️ Advanced parameters"),
    "advanced_note": ("Os padrões reproduzem o MATLAB. Altere só se souber o efeito.",
                      "Defaults reproduce the MATLAB version. Change them only if you know the effect."),
    "alert": ("Divergência de impacto (diferença mínima)", "Impact divergence (minimum difference)"),
    "alert_help": ("Sinaliza requisitos em que especialistas diferem em pelo menos este valor no Impacto.",
                   "Flags requirements where experts differ by at least this value in Impact."),
    "seed_km": ("Semente do K-means", "K-means seed"),
    "execution": ("Execução", "Run"),
    "run": ("▶ Executar SiPREM", "▶ Run SiPREM"),
    "key_rule": ("Regra KEY", "KEY rule"),
    "key_threshold": ("Limiar: % de especialistas com impacto máximo", "Threshold: % of experts giving maximum impact"),
    "key_threshold_help": ("O padrão da dissertação é 50%. A mudança vale na hora, sem executar de novo.",
                           "The dissertation default is 50%. Changes apply immediately, no need to run again."),
    "display": ("Exibição", "Display"),
    "per_page": ("Requisitos por página (gráficos)", "Requirements per page (charts)"),
    "margin": ("Classe incerta: margem até a fronteira", "Uncertain class: margin to the boundary"),
    "margin_help": ("Requisito a menos desta fração da distância entre centroides de uma fronteira de classe.",
                    "Requirement closer to a class boundary than this fraction of the distance between centroids."),
    "guide_ex": ("Guia e exemplos", "Guide and examples"),
    "guide": ("📘 Guia do usuário (PDF)", "📘 User guide (PDF, in Portuguese)"),
    "ex_req": ("📊 Modelo: avaliações", "📊 Template: assessments"),
    "ex_fahp": ("⚖️ Modelo: pesos FAHP", "⚖️ Template: FAHP weights"),
    # ------------------------------------------------ execução
    "need_files": ("Selecione as duas planilhas antes de executar.", "Select both spreadsheets before running."),
    "start_upload": ("Envie as duas planilhas na barra lateral e clique em **Executar SiPREM**.",
                     "Upload both spreadsheets in the sidebar and click **Run SiPREM**."),
    "running": ("Executando FAHP + Fuzzy PROMETHEE + classificação...", "Running FAHP + Fuzzy PROMETHEE + classification..."),
    "input_problems": ("Encontrei problemas nas planilhas. Corrija e execute novamente:",
                       "Problems found in the spreadsheets. Fix them and run again:"),
    "run_failed": ("Não foi possível executar o SiPREM com os dados enviados.", "SiPREM could not run with the data provided."),
    "tech_details": ("Detalhes técnicos", "Technical details"),
    "params_changed": ("Os parâmetros avançados mudaram desde a última execução. Clique em **Executar SiPREM** para aplicá-los.",
                       "Advanced parameters changed since the last run. Click **Run SiPREM** to apply them."),
    "fallback": ("Nenhuma aba seguiu o padrão E1, E2… / Especialista N; usei todas as abas, exceto a última, como especialistas ({names}).",
                 "No sheet followed the pattern E1, E2… / Expert N; all sheets except the last were used as experts ({names})."),
    # ------------------------------------------------ resultado
    "result": ("Resultado", "Result"),
    "source": ("Entrada: {source}", "Input: {source}"),
    "source_example": ("planilhas de exemplo", "example spreadsheets"),
    "source_session": ("sessão {code}, {n} resposta(s)", "session {code}, {n} response(s)"),
    "experts": ("Especialistas", "Experts"), "requirements": ("Requisitos", "Requirements"),
    "uncertain": ("Classe incerta", "Uncertain class"), "divergence": ("Divergência de impacto", "Impact divergence"),
    "tab_rank": ("🏆 Ranking", "🏆 Ranking"), "tab_charts": ("📈 Gráficos", "📈 Charts"),
    "tab_robust": ("🎲 Robustez", "🎲 Robustness"), "tab_experts": ("👥 Especialistas", "👥 Experts"),
    "tab_inputs": ("ℹ️ Entradas", "ℹ️ Inputs"),
    "search": ("Buscar (ID ou texto da descrição)", "Search (ID or description text)"),
    "class": ("Classe", "Class"),
    "only_uncertain": ("Só classe incerta", "Uncertain class only"),
    "only_div": ("Só com divergência", "Divergent only"),
    "count": ("{n} de {total} requisitos. Clique no cabeçalho de uma coluna para ordenar.",
              "{n} of {total} requirements. Click a column header to sort."),
    "dl_excel": ("⬇️ Excel completo", "⬇️ Full Excel"), "dl_html": ("⬇️ Relatório (HTML)", "⬇️ Report (HTML)"),
    "dl_csv": ("⬇️ Ranking filtrado (CSV)", "⬇️ Filtered ranking (CSV)"),
    "f_excel": ("Resultado_SiPREM.xlsx", "SiPREM_Results.xlsx"), "f_html": ("Relatorio_SiPREM.html", "SiPREM_Report.html"),
    "f_csv": ("Ranking_SiPREM.csv", "SiPREM_Ranking.csv"),
    "why": ("Por que este requisito ficou nesta posição?", "Why is this requirement in this position?"),
    "none_filtered": ("Nenhum requisito com os filtros atuais.", "No requirement matches the current filters."),
    "choose_req": ("Escolha um requisito", "Choose a requirement"),
    "position": ("Posição", "Rank"), "net_flow": ("Φ líquido", "Net Φ"),
    "contrib_title": ("Contribuição de cada critério (peso × fluxo unicritério)", "Contribution of each criterion (weight × single-criterion flow)"),
    "contrib_axis": ("Contribuição aproximada ao Φ líquido", "Approximate contribution to net Φ"),
    "contrib_note": ("Aproximação para interpretação: positivo favorece o requisito, negativo o penaliza.",
                     "Approximation for interpretation: positive favors the requirement, negative penalizes it."),
    "each_view": ("**Visão de cada especialista**", "**View of each expert**"),
    # ------------------------------------------------ gráficos
    "weights_head": ("Pesos dos critérios — FAHP-Express", "Criteria weights — FAHP-Express"),
    "weights_note": ("Barras = peso do grupo; pontos = pesos individuais dos especialistas.",
                     "Bars = group weight; dots = individual expert weights."),
    "weights_title": ("Pesos dos critérios (FAHP-Express)", "Criteria weights (FAHP-Express)"),
    "criterion": ("Critério", "Criterion"), "criteria": ("Critérios", "Criteria"), "weight": ("Peso", "Weight"),
    "group_weight": ("Peso do grupo", "Group weight"),
    "maps_head": ("Mapas por faixa do ranking", "Maps by ranking range"),
    "range": ("Faixa de requisitos (ordem do ranking SIPREM)", "Requirement range (SIPREM ranking order)"),
    "range_label": ("Posições {a} a {b}", "Positions {a} to {b}"),
    "ranks_md": ("**Posições no ranking**", "**Ranking positions**"),
    "classes_md": ("**Classificações por fonte**", "**Classes by source**"),
    "rank_title": ("Posições no ranking — especialistas vs SIPREM (posições {a} a {b})",
                   "Ranking positions — experts vs SIPREM (positions {a} to {b})"),
    "class_title": ("Classificações por fonte (posições {a} a {b} do ranking SIPREM)",
                    "Classes by source (positions {a} to {b} of the SIPREM ranking)"),
    "source_axis": ("Fonte", "Source"), "req_axis": ("Requisito (posição SIPREM)", "Requirement (SIPREM rank)"),
    "pct_pairs": ("{v}% dos pares", "{v}% of pairs"),
    "comparable": ("Comparáveis (um domina o outro)", "Comparable (one dominates)"),
    "indifferent": ("Indiferentes", "Indifferent"), "incomparable": ("Incomparáveis", "Incomparable"),
    "rel_note": ("P = domina; P− = dominado; I = indiferente; R = incomparável. A matriz completa está no Excel.",
                 "P = dominates; P− = dominated; I = indifferent; R = incomparable. The full matrix is in the Excel file."),
    "rel_title": ("Fuzzy PROMETHEE I — posições {a} a {b} (linha i em relação à coluna j)",
                  "Fuzzy PROMETHEE I — positions {a} to {b} (row i relative to column j)"),
    "rel": ("Relação", "Relation"), "req_i": ("Requisito i", "Requirement i"), "req_j": ("Requisito j", "Requirement j"),
    "dominated": ("P− (dominado)", "P− (dominated)"), "ind_s": ("I (indiferente)", "I (indifferent)"),
    "dominates": ("P (domina)", "P (dominates)"), "inc_s": ("R (incomparável)", "R (incomparable)"),
    "gaia_head": ("GAIA — fluxos líquidos unicritério", "GAIA — single-criterion net flows"),
    "gaia_title": ("GAIA — fluxos líquidos unicritério (informação preservada: {v}%)",
                   "GAIA — single-criterion net flows (information preserved: {v}%)"),
    "axis_n": ("Eixo {n} ({v}%)", "Axis {n} ({v}%)"),
    # ------------------------------------------------ robustez
    "mc_head": ("Monte Carlo: quão estável é a classe de cada requisito?", "Monte Carlo: how stable is each requirement's class?"),
    "mc_intro": ("Em cada simulação, os pesos e as avaliações são sorteados entre os julgamentos dos próprios especialistas, "
                 "e o SiPREM é executado de novo.",
                 "In each simulation, weights and assessments are drawn from the experts' own judgments and SiPREM runs again."),
    "mc_iter": ("Número de simulações", "Number of simulations"), "mc_seed": ("Semente do Monte Carlo", "Monte Carlo seed"),
    "mc_running": ("Executando {n} simulações...", "Running {n} simulations..."),
    "mc_rho": ("Spearman com o ranking", "Spearman vs. ranking"),
    "mc_top": ("Mantidos no top {n}", "Kept in the top {n}"),
    "mc_title": ("Probabilidade de classificação por requisito ({n} simulações)", "Classification probability by requirement ({n} simulations)"),
    "prob_axis": ("Probabilidade (%)", "Probability (%)"),
    "mc_note": ("A probabilidade de KEY reproduz a proporção de especialistas que deram impacto máximo: mede consenso, e por isso "
                "não muda com o limiar da regra KEY. O sorteio só recombina julgamentos observados; com poucos especialistas, "
                "a incerteza real pode ser maior.",
                "The KEY probability reproduces the share of experts who gave maximum impact: it measures consensus and therefore "
                "does not change with the KEY rule threshold. Sampling only recombines observed judgments; with few experts, "
                "the real uncertainty may be larger."),
    "mc_table": ("Tabela das simulações", "Simulation table"),
    "mc_conv": ("Convergência das probabilidades de um requisito", "Convergence of one requirement's probabilities"),
    "mc_conv_x": ("Simulações acumuladas", "Accumulated simulations"),
    "mc_one": ("Há só um especialista: não existe variação entre julgamentos para simular.",
               "There is only one expert: there is no variation between judgments to simulate."),
    "thr_head": ("Limiar da regra KEY", "KEY rule threshold"),
    "thr_note": ("Com o limiar de {t}%, {n} requisito(s) são KEY. Mude o limiar na barra lateral para ver o efeito em todo o resultado.",
                 "With a {t}% threshold, {n} requirement(s) are KEY. Change the threshold in the sidebar to see the effect on the whole result."),
    "thr_title": ("Número de requisitos KEY por limiar", "Number of KEY requirements by threshold"),
    "thr_x": ("Limiar (% dos especialistas com impacto máximo)", "Threshold (% of experts giving maximum impact)"),
    "thr_y": ("Requisitos KEY", "KEY requirements"), "thr_cur": ("Limiar atual", "Current threshold"),
    "loo_head": ("Influência de cada especialista", "Influence of each expert"),
    "loo_intro": ("O ranking e as classes são refeitos sem um especialista de cada vez.",
                  "Ranking and classes are recalculated leaving out one expert at a time."),
    "loo_title": ("Spearman com o ranking completo, sem cada especialista", "Spearman vs. the full ranking, without each expert"),
    "loo_x": ("Especialista removido", "Removed expert"),
    "loo_pick": ("Ver o que muda sem", "See what changes without"),
    "loo_changes": ("**{n}** requisitos mudam de posição e **{c}** mudam de classe sem {e}.",
                    "**{n}** requirements change position and **{c}** change class without {e}."),
    "loo_none": ("Nada muda.", "Nothing changes."),
    "loo_one": ("São necessários pelo menos dois especialistas para esta análise.", "At least two experts are needed for this analysis."),
    # ------------------------------------------------ especialistas
    "adh_head": ("Aderência de cada especialista ao grupo", "Agreement of each expert with the group"),
    "diff_head": ("Distribuição das diferenças em relação ao grupo", "Distribution of differences from the group"),
    "diff_rank": ("Diferença absoluta de posição: especialista vs grupo SIPREM", "Absolute rank difference: expert vs SIPREM group"),
    "diff_class": ("Diferença absoluta de classe (KEY, G1, G2, G3): especialista vs grupo SIPREM",
                   "Absolute class difference (KEY, G1, G2, G3): expert vs SIPREM group"),
    "d_rank": ("|Δ posição|", "|Δ rank|"), "d_class": ("|Δ classe|", "|Δ class|"),
    "expert": ("Especialista", "Expert"),
    "conc_head": ("Concordância entre fontes", "Agreement between sources"),
    "kappa": ("Kappa de Cohen (classes)", "Cohen's kappa (classes)"), "spear": ("Spearman (posições)", "Spearman (ranks)"),
    "data_head": ("Dados por especialista", "Data by expert"),
    "phi_ind": ("**Φ líquido individual**", "**Individual net Φ**"), "imp_inf": ("**Impacto informado**", "**Reported impact**"),
    # ------------------------------------------------ entradas
    "sheets_req": ("**Especialistas (avaliações):**", "**Experts (assessments):**"),
    "sheets_req_ign": ("**Abas ignoradas (avaliações):**", "**Ignored sheets (assessments):**"),
    "sheets_fahp": ("**Especialistas (FAHP):**", "**Experts (FAHP):**"),
    "sheets_fahp_ign": ("**Abas ignoradas (FAHP):**", "**Ignored sheets (FAHP):**"),
    "weights_md": ("**Pesos dos critérios**", "**Criteria weights**"),
    "config_md": ("**Configuração do PROMETHEE**", "**PROMETHEE settings**"),
    "maximize": ("Maximizar", "Maximize"), "minimize": ("Minimizar", "Minimize"),
    # ------------------------------------------------ preenchimento na tela
    "fill_head": ("Preencher na tela", "Fill in on screen"),
    "fill_intro": ("O coordenador cria uma sessão com a lista de requisitos e passa o código aos especialistas. "
                   "Cada um responde no próprio computador, e o coordenador executa o SiPREM com as respostas reunidas.",
                   "The coordinator creates a session with the requirements list and shares the code with the experts. "
                   "Each one answers on their own computer, and the coordinator runs SiPREM with all responses combined."),
    "privacy": ("As respostas ficam guardadas no servidor onde este site está hospedado. Não use esta opção com requisitos "
                "sigilosos: nesse caso, rode o SiPREM no próprio computador.",
                "Responses are stored on the server hosting this site. Do not use this option with classified requirements: "
                "in that case, run SiPREM on your own computer."),
    "role": ("Você é", "You are"), "role_expert": ("Especialista", "Expert"), "role_coord": ("Coordenador", "Coordinator"),
    "code": ("Código da sessão", "Session code"), "coord_key": ("Chave do coordenador", "Coordinator key"),
    "personal_key": ("Sua chave pessoal", "Your personal key"),
    "your_name": ("Seu nome ou identificação", "Your name or identifier"),
    "enter": ("Entrar", "Enter"), "leave": ("Sair desta sessão", "Leave this session"),
    "first_time": ("Primeira vez", "First time"), "come_back": ("Continuar uma resposta", "Resume a response"),
    "bad_code": ("Código não encontrado. Confira com o coordenador.", "Code not found. Check with the coordinator."),
    "bad_key": ("Código ou chave incorretos.", "Incorrect code or key."),
    "need_name": ("Informe seu nome ou identificação.", "Enter your name or identifier."),
    "name_taken": ("Já há uma resposta com este nome. Use “Continuar uma resposta” ou escolha outro nome.",
                   "There is already a response under this name. Use “Resume a response” or choose another name."),
    "too_many": ("Esta sessão atingiu o limite de {n} especialistas.", "This session reached the limit of {n} experts."),
    "your_key_is": ("Você é o **{label}**. Guarde sua chave pessoal para voltar depois: **{key}**",
                    "You are **{label}**. Keep your personal key to come back later: **{key}**"),
    "step_weights": ("Passo 1. Importância dos critérios", "Step 1. Importance of the criteria"),
    "step_weights_help": ("Compare o Impacto na Missão com cada um dos outros critérios.",
                          "Compare Mission Impact with each of the other criteria."),
    "how_much": ("Impacto na Missão em relação a: {c}", "Mission Impact compared with: {c}"),
    "choose": ("Escolha", "Choose"),
    "step_eval": ("Passo 2. Avaliação dos requisitos", "Step 2. Requirement assessment"),
    "step_eval_help": ("Clique duas vezes em uma célula para escolher o nível. Em Custo, Prazo e Risco, “Muito alto” significa mais caro, "
                       "mais demorado e mais arriscado.",
                       "Double-click a cell to choose the level. For Cost, Schedule and Risk, “Very high” means more expensive, "
                       "slower and riskier."),
    "progress": ("{a} de {b} respostas preenchidas", "{a} of {b} answers completed"),
    "save_draft": ("Salvar rascunho", "Save draft"), "submit": ("Enviar respostas", "Submit answers"),
    "draft_saved": ("Rascunho salvo. Ele só entra no cálculo depois de enviado.", "Draft saved. It only counts after you submit it."),
    "submitted_ok": ("Respostas enviadas. Você ainda pode alterar e enviar de novo.", "Answers submitted. You can still change and resubmit them."),
    "incomplete": ("Faltam {n} respostas. Complete todas antes de enviar.", "{n} answers are missing. Complete all of them before submitting."),
    "save_failed": ("Esta resposta não existe mais; o coordenador pode ter removido. Fale com ele.",
                    "This response no longer exists; the coordinator may have removed it. Contact them."),
    "new_session": ("Criar sessão", "Create session"), "open_session": ("Abrir sessão", "Open session"),
    "session_title": ("Nome da sessão", "Session name"),
    "session_default": ("Priorização de requisitos", "Requirements prioritization"),
    "reqs_text": ("Requisitos, um por linha", "Requirements, one per line"),
    "reqs_ph": ("R1; Possuir alcance mínimo de 11 km\nR2; Ser rebocado por viatura leve",
                "R1; Minimum range of 11 km\nR2; Towable by a light vehicle"),
    "reqs_help": ("Use “ID; descrição”. Sem o ID, o sistema numera R1, R2…", "Use “ID; description”. Without an ID, the system numbers them R1, R2…"),
    "reqs_file": ("Ou envie um Excel com ID e descrição nas duas primeiras colunas", "Or upload an Excel file with ID and description in the first two columns"),
    "reqs_few": ("Informe pelo menos 2 requisitos.", "Enter at least 2 requirements."),
    "reqs_many": ("O limite é de {n} requisitos por sessão.", "The limit is {n} requirements per session."),
    "reqs_dup": ("IDs repetidos: {ids}.", "Repeated IDs: {ids}."),
    "reqs_badfile": ("Não consegui ler esse arquivo Excel.", "Could not read that Excel file."),
    "created": ("Sessão criada. Anote os dois códigos agora: a chave do coordenador não aparece de novo.",
                "Session created. Write down both codes now: the coordinator key will not be shown again."),
    "share": ("Passe aos especialistas só o **código da sessão**.", "Give the experts only the **session code**."),
    "responses": ("Respostas", "Responses"), "no_responses": ("Ninguém respondeu ainda.", "No one has answered yet."),
    "refresh": ("🔄 Atualizar", "🔄 Refresh"),
    "st_sent": ("Enviada", "Submitted"), "st_draft": ("Rascunho", "Draft"),
    "run_session": ("▶ Executar SiPREM com {n} resposta(s)", "▶ Run SiPREM with {n} response(s)"),
    "stale": ("Há respostas novas ou alteradas desde a última execução. Execute de novo para incluí-las.",
              "There are new or changed responses since the last run. Run again to include them."),
    "dl_req": ("⬇️ Planilha de avaliações", "⬇️ Assessment spreadsheet"), "dl_fahp": ("⬇️ Planilha FAHP", "⬇️ FAHP spreadsheet"),
    "f_req": ("Avaliacoes_{code}.xlsx", "Assessments_{code}.xlsx"), "f_fahp": ("Pesos_FAHP_{code}.xlsx", "FAHP_Weights_{code}.xlsx"),
    "backup": ("Baixe as duas planilhas como cópia de segurança. O servidor pode apagar as sessões quando o site é reiniciado; "
               "com as planilhas, basta usar “Enviar planilhas”.",
               "Download both spreadsheets as a backup. The server may erase sessions when the site restarts; "
               "with the spreadsheets, just use “Upload spreadsheets”."),
    "manage": ("Remover resposta ou apagar a sessão", "Remove a response or delete the session"),
    "remove_which": ("Resposta a remover", "Response to remove"), "remove": ("Remover resposta", "Remove response"),
    "confirm_delete": ("Quero apagar a sessão e todas as respostas", "I want to delete the session and all responses"),
    "delete": ("Apagar sessão", "Delete session"),
    # ------------------------------------------------ relatório / excel
    "report": ("Relatório SiPREM", "SiPREM Report"),
    "report_meta": ("Gerado em {when} — {r} requisitos, {e} especialistas ({names}). Limiar KEY: {t}%.",
                    "Generated on {when} — {r} requirements, {e} experts ({names}). KEY threshold: {t}%."),
    "r_dist": ("Distribuição das classes", "Class distribution"), "r_top": ("Os {n} primeiros do ranking", "Top {n} of the ranking"),
    "r_unc": ("Requisitos com classe incerta (perto da fronteira, margem < {m})", "Requirements with uncertain class (near the boundary, margin < {m})"),
    "r_div": ("Divergência de impacto entre especialistas (diferença ≥ {n})", "Impact divergence between experts (difference ≥ {n})"),
    "r_mc": ("Monte Carlo ({n} simulações): probabilidade de cada classe", "Monte Carlo ({n} simulations): probability of each class"),
    "r_none": ("Nenhum.", "None."),
    "r_foot": ("SiPREM — FAHP-Express + Fuzzy PROMETHEE. KEY: pelo menos {t}% dos especialistas com impacto máximo; demais por "
               "K-means (3 grupos) sobre o fluxo líquido.",
               "SiPREM — FAHP-Express + Fuzzy PROMETHEE. KEY: at least {t}% of experts giving maximum impact; the rest by "
               "K-means (3 groups) on the net flow."),
    "s_rank": ("Ranking", "Ranking"), "s_phi": ("Phi_Rank_por_Especialista", "Phi_Rank_by_Expert"), "s_imp": ("Impacto", "Impact"),
    "s_cls": ("Classes_por_Especialista", "Classes_by_Expert"), "s_con": ("Contribuicao_Criterios", "Criteria_Contribution"),
    "s_w": ("Pesos_FAHP", "FAHP_Weights"), "s_adh": ("Aderencia_Especialistas", "Expert_Agreement"),
    "s_kap": ("Kappa_Classes", "Kappa_Classes"), "s_spe": ("Spearman_Ranking", "Spearman_Ranking"),
    "s_rel": ("Relacoes_PROMETHEE_I", "PROMETHEE_I_Relations"), "s_cfg": ("Configuracao", "Settings"),
    "s_mc": ("Monte_Carlo", "Monte_Carlo"), "s_thr": ("Limiar_KEY", "KEY_Threshold"), "s_loo": ("Influencia_Especialistas", "Expert_Influence"),
    # ------------------------------------------------ erros das planilhas
    "e_more": ("... e mais {n} problema(s).", "... and {n} more problem(s)."),
    "e_empty": ("célula vazia", "empty cell"), "e_nan": ("valor NaN/inf", "NaN/inf value"),
    "e_range": ("valor numérico {v} fora da escala 1–7", "numeric value {v} outside the 1–7 scale"),
    "e_ling": ("valor linguístico desconhecido: {v}", "unknown linguistic value: {v}"),
    "e_saaty": ("escala Saaty não reconhecida: {v}", "unrecognized Saaty value: {v}"),
    "e_saaty_range": ("valor {v} fora da escala de Saaty 1–9", "value {v} outside the Saaty 1–9 scale"),
    "e_no_sheet": ("Nenhuma aba de especialista foi encontrada.", "No expert sheet was found."),
    "e_no_sheet_fahp": ("Nenhuma aba de especialista foi encontrada na planilha FAHP.", "No expert sheet was found in the FAHP spreadsheet."),
    "e_cols": ("Aba '{s}': são necessárias pelo menos {need} colunas (ID, descrição e {k} critérios); encontradas {got}.",
               "Sheet '{s}': at least {need} columns are required (ID, description and {k} criteria); found {got}."),
    "e_rows": ("Aba '{s}': são necessários pelo menos 2 requisitos.", "Sheet '{s}': at least 2 requirements are required."),
    "e_id": ("Aba '{s}', linha {row}: ID do requisito vazio.", "Sheet '{s}', row {row}: empty requirement ID."),
    "e_dup": ("Aba '{s}': IDs duplicados (ex.: {ids}).", "Sheet '{s}': duplicated IDs (e.g.: {ids})."),
    "e_count": ("Aba '{s}': {a} requisitos, mas a primeira aba tem {b}.", "Sheet '{s}': {a} requirements, but the first sheet has {b}."),
    "e_diff": ("Aba '{s}', linha {row}: ID {a} difere da primeira aba ({b}). Todas as abas devem ter os mesmos IDs na mesma ordem.",
               "Sheet '{s}', row {row}: ID {a} differs from the first sheet ({b}). All sheets must have the same IDs in the same order."),
    "e_cell": ("Aba '{s}', linha {row} (requisito {rid}), coluna '{c}': {err}.", "Sheet '{s}', row {row} (requirement {rid}), column '{c}': {err}."),
    "e_fahp_row": ("Aba FAHP '{s}': a linha 4 (B4:F4) com os {k} julgamentos de referência não foi encontrada.",
                   "FAHP sheet '{s}': row 4 (B4:F4) with the {k} reference judgments was not found."),
    "e_fahp_cell": ("Aba FAHP '{s}', célula {cell}: {err}.", "FAHP sheet '{s}', cell {cell}: {err}."),
    "e_experts": ("A planilha de avaliações tem {a} especialista(s) ({an}), mas a planilha FAHP tem {b} ({bn}). "
                  "Os dois arquivos precisam ter os mesmos especialistas.",
                  "The assessment spreadsheet has {a} expert(s) ({an}), but the FAHP spreadsheet has {b} ({bn}). "
                  "Both files must have the same experts."),
    "w_reorder": ("As abas dos especialistas estavam em ordens diferentes nas duas planilhas; os pesos FAHP foram reordenados pelo nome da aba.",
                  "Expert sheets were in different orders in the two spreadsheets; FAHP weights were reordered by sheet name."),
    "w_names": ("Os nomes das abas de especialistas diferem entre as planilhas ({an} × {bn}). Os pesos FAHP foram associados às avaliações pela POSIÇÃO das abas.",
                "Expert sheet names differ between the spreadsheets ({an} × {bn}). FAHP weights were matched to assessments by sheet POSITION."),
    "e_qp": ("{c}: o limiar q ({q}) não pode ser maior que p ({p}).", "{c}: threshold q ({q}) cannot be greater than p ({p})."),
}


def _i(lang):
    return 1 if lang == "en" else 0


def t(key, lang="pt", /, **kw):
    text = T[key][_i(lang)]
    if not kw:
        return text
    return text.format(**{k: v.render(lang) if isinstance(v, Msg) else v for k, v in kw.items()})


class Msg(str):
    """Mensagem traduzível: como texto comum sai em português; render('en') traduz."""

    def __new__(cls, key, /, **params):
        obj = super().__new__(cls, t(key, "pt", **params))
        obj.key, obj.params = key, params
        return obj

    def render(self, lang="pt"):
        return t(self.key, lang, **self.params)

    def __reduce__(self):
        return _rebuild_msg, (self.key, self.params)


def _rebuild_msg(key, params):
    return Msg(key, **params)


def render(message, lang="pt"):
    return message.render(lang) if isinstance(message, Msg) else str(message)


def class_label(name, lang="pt"):
    pair = CLASS_LABELS.get(str(name))
    return pair[_i(lang)] if pair else str(name)


def criteria_labels(lang="pt"):
    return list(CRITERIA_LABELS["en" if lang == "en" else "pt"])


def col(name, lang="pt"):
    pair = COLUMNS.get(name)
    return pair[_i(lang)] if pair else name


def fmt_num(value, lang="pt", spec="g"):
    """26.5 -> '26,5' em português e '26.5' em inglês."""
    text = format(float(value), spec)
    return text if lang == "en" else text.replace(".", ",")


def localize(df, lang="pt"):
    """Traduz nomes de colunas e de classes de uma tabela, só para exibir ou exportar."""
    out = df.copy()
    for c in out.columns:
        if out[c].dtype == object or str(out[c].dtype) in ("str", "string"):
            out[c] = out[c].map(lambda v: class_label(v, lang) if isinstance(v, str) and v in CLASS_LABELS else v)
    out.columns = [col(c, lang) if isinstance(c, str) else c for c in out.columns]
    return out
