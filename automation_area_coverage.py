"""Coverage map: every catalogued idea area gets a specific function
or an explicit, area-specific plan template.

The idea catalogues hold 2,340 catalogued ideas in 117 areas
(automation_ideas1000: 50 areas, automation_ideas_next: 27,
automation_ideas_more: 40).  This module maps each of those 117
areas exactly once, honestly:

- ``kind == "specific_function"``: an existing concrete function
  already does a specific job in that area (named as
  ``module:function``; 44 of the 47 deepening functions are mapped
  this way, plus specific functions from other modules).  The
  function covers part of the area, not the whole area.
- ``kind == "plan_template"``: no existing specific function
  genuinely covers the area yet, so the area gets its own explicit
  plan template with area-specific inputs and checks -- not a
  generic copy-paste.

Hard safety line (never removed): everything here only plans.
``executes``, ``sends``, ``spends``, ``deletes``, ``moves_robot``,
``tracks_people`` and ``execution_allowed`` are always False.
A plan is ready only with a named supervisor confirming with
exactly ``True`` and, in professional areas, a named responsible
professional.  Weapons, war, mass destruction, crime and bypassing
approval are refused, including disguised/base64 forms, reusing
``automation_decision.robust_refusal_check`` and
``automation_ideas1000._forbidden`` when importable.  Sensitive
data in caller facts is masked and never echoed.  Unknown areas
and junk input never crash and never return green.

No network calls and no third-party dependencies.
"""

from __future__ import annotations

import importlib
import math
import re

try:  # reuse the consensus refusal/masking layer when available
    from automation_decision import mask_sensitive as _decision_mask
    from automation_decision import robust_refusal_check as _decision_refusal
except Exception:  # pragma: no cover - standalone fallback
    _decision_mask = None
    _decision_refusal = None

try:
    from automation_ideas1000 import _forbidden as _ideas_forbidden
except Exception:  # pragma: no cover - standalone fallback
    _ideas_forbidden = None


# Explicit coverage map, keyed by the exact area name used in the
# idea catalogues.  ``function`` is set only for specific_function
# entries; plan_template entries carry their own inputs/checks.
AREA_TEMPLATES = {
    'Casa e cozinha':
        {'area': 'Casa e cozinha',
         'template_id': 'area-casa-e-cozinha',
         'kind': 'specific_function',
         'function': 'automation_deepening:weekly_meal_shopping_plan',
         'inputs': ['itens da geladeira e despensa com vencimento',
                    'número de pessoas e refeições da semana',
                    'orçamento de mercado declarado'],
         'checks': ['vencidos fora do cardápio',
                    'quantidades por pessoa sem exagero',
                    'lista de compras dentro do orçamento'],
         'approval_point': 'dono aprova o cardápio e a lista antes de comprar',
         'professional_required': False,
         'stop_conditions': ['parar se houver alimento vencido ou cheiro '
                             'estranho e descartar com decisão humana',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Limpeza e manutenção doméstica':
        {'area': 'Limpeza e manutenção doméstica',
         'template_id': 'area-limpeza-e-manutencao-domestica',
         'kind': 'specific_function',
         'function': 'automation_home_shop_field_money:home_maintenance_diary',
         'inputs': ['cômodos e tarefas de limpeza',
                    'datas da última manutenção de cada item',
                    'produtos de limpeza disponíveis em casa'],
         'checks': ['calha, lâmpadas e pilhas com data registrada',
                    'produto nunca misturado com outro',
                    'tarefa elétrica ou em altura fora do plano caseiro'],
         'approval_point': 'morador aprova o calendário de limpeza e '
                           'manutenção',
         'professional_required': False,
         'stop_conditions': ['parar diante de fio exposto, vazamento grande ou '
                             'trabalho em altura e chamar profissional',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Família e crianças':
        {'area': 'Família e crianças',
         'template_id': 'area-familia-e-criancas',
         'kind': 'specific_function',
         'function': 'automation_area_batches:family_children_daily_routine_checklist_plan',
         'inputs': ['rotina da manhã e da noite das crianças',
                    'material escolar do dia seguinte',
                    'consultas e vacinas registradas pela família'],
         'checks': ['responsável nomeado confere a rotina',
                    'nenhum dado da criança sai do plano',
                    'horário de tela e sono combinados em família'],
         'approval_point': 'pai, mãe ou responsável aprova a rotina das '
                           'crianças',
         'professional_required': True,
         'stop_conditions': ['parar se faltar responsável nomeado ou se '
                             'pedirem rastrear a criança',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Idosos e cuidadores':
        {'area': 'Idosos e cuidadores',
         'template_id': 'area-idosos-e-cuidadores',
         'kind': 'specific_function',
         'function': 'automation_deepening:fall_risk_home_checklist',
         'inputs': ['cômodos por onde a pessoa idosa anda',
                    'tapetes, fios e iluminação noturna',
                    'consultas e exames recentes para levar'],
         'checks': ['corrimão e luz de corredor conferidos',
                    'risco de queda anotado sem diagnóstico',
                    'cuidador nomeado para cada tarefa'],
         'approval_point': 'cuidador ou familiar responsável aprova as '
                           'mudanças na casa',
         'professional_required': True,
         'stop_conditions': ['parar e chamar profissional de saúde se houver '
                             'queda, dor ou sintoma novo',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Animais de estimação':
        {'area': 'Animais de estimação',
         'template_id': 'area-animais-de-estimacao',
         'kind': 'specific_function',
         'function': 'automation_deepening_next:pet_care_preventive_schedule_plan',
         'inputs': ['espécie, idade e peso do pet',
                    'vacinas e vermífugo já aplicados com datas',
                    'ração e rotina de passeio declaradas'],
         'checks': ['datas de vacina conferidas com a carteirinha',
                    'peso anotado sem mudar a ração por conta própria',
                    'banho e tosa sem produto tóxico para o animal'],
         'approval_point': 'dono do pet aprova o calendário de cuidados',
         'professional_required': False,
         'stop_conditions': ['parar e procurar veterinário se o animal parar '
                             'de comer ou ficar apático',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Jardim e horta urbana':
        {'area': 'Jardim e horta urbana',
         'template_id': 'area-jardim-e-horta-urbana',
         'kind': 'specific_function',
         'function': 'automation_deepening:irrigation_schedule_by_moisture_plan',
         'inputs': ['plantas e canteiros da horta',
                    'umidade do solo medida ou observada',
                    'previsão de chuva declarada pela pessoa'],
         'checks': ['rega só quando o solo estiver seco',
                    'quantidade de água por canteiro anotada',
                    'colheita registrada por data e peso'],
         'approval_point': 'jardineiro da casa aprova dias e horários de rega',
         'professional_required': False,
         'stop_conditions': ['parar a rega planejada se houver chuva forte ou '
                             'encharcamento',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Lojinha e varejo':
        {'area': 'Lojinha e varejo',
         'template_id': 'area-lojinha-e-varejo',
         'kind': 'specific_function',
         'function': 'automation_deepening:stock_expiry_markdown_plan',
         'inputs': ['produtos em estoque com validade e quantidade',
                    'preço de custo e de venda de cada item',
                    'itens que mais vendem na semana'],
         'checks': ['produto vencido nunca entra em promoção',
                    'desconto calculado sem vender abaixo do custo combinado',
                    'estoque baixo sinalizado para o dono decidir'],
         'approval_point': 'dono da lojinha aprova preços e promoções',
         'professional_required': False,
         'stop_conditions': ['parar se o estoque contado não bater com o '
                             'registro',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Restaurante e comida':
        {'area': 'Restaurante e comida',
         'template_id': 'area-restaurante-e-comida',
         'kind': 'specific_function',
         'function': 'automation_home_shop_field_money:end_of_day_leftovers',
         'inputs': ['pratos do dia e sobras ao fechar',
                    'temperatura das geladeiras e freezers',
                    'ficha de custo por prato'],
         'checks': ['sobra reaproveitável separada da que vai para descarte',
                    'temperatura fora da faixa vira alerta ao responsável',
                    'validade conferida antes de servir'],
         'approval_point': 'responsável pela cozinha aprova o destino das '
                           'sobras',
         'professional_required': False,
         'stop_conditions': ['parar e descartar com decisão humana se houver '
                             'dúvida sobre conservação',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Serviços de autônomos':
        {'area': 'Serviços de autônomos',
         'template_id': 'area-servicos-de-autonomos',
         'kind': 'specific_function',
         'function': 'automation_home_shop_field_money:freelancer_receipt_draft',
         'inputs': ['serviços feitos e horas por cliente',
                    'valor combinado de cada serviço',
                    'despesas do mês do autônomo'],
         'checks': ['recibo em rascunho conferido antes de enviar',
                    'total do mês somado para o contador',
                    'nenhum cliente cobrado sem aprovação do autônomo'],
         'approval_point': 'autônomo aprova orçamento, recibo e agenda',
         'professional_required': False,
         'stop_conditions': ['parar se o valor combinado não estiver claro com '
                             'o cliente',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Escritório e administração':
        {'area': 'Escritório e administração',
         'template_id': 'area-escritorio-e-administracao',
         'kind': 'specific_function',
         'function': 'automation_area_batches:office_meeting_actions_draft_plan',
         'inputs': ['e-mails e tarefas por urgência',
                    'pauta e participantes da reunião',
                    'decisões anteriores registradas'],
         'checks': ['urgente separado do que pode esperar',
                    'ata com responsável e prazo por decisão',
                    'documento sigiloso fora do resumo compartilhado'],
         'approval_point': 'responsável do escritório aprova pauta e ata',
         'professional_required': False,
         'stop_conditions': ['parar se a reunião envolver dado pessoal de '
                             'funcionário sem necessidade',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Campo e grãos':
        {'area': 'Campo e grãos',
         'template_id': 'area-campo-e-graos',
         'kind': 'specific_function',
         'function': 'automation_home_shop_field_money:harvest_window_plan',
         'inputs': ['talhão, cultura e estágio da lavoura',
                    'previsão de chuva oficial declarada',
                    'umidade do solo e preço de semente cotado'],
         'checks': ['janela de colheita comparada com a previsão',
                    'preço de fornecedor registrado com data',
                    'decisão de plantar ou colher é do produtor'],
         'approval_point': 'produtor aprova o dia de plantio ou colheita',
         'professional_required': False,
         'stop_conditions': ['parar se a previsão indicar tempestade ou solo '
                             'encharcado',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Pecuária e animais de fazenda':
        {'area': 'Pecuária e animais de fazenda',
         'template_id': 'area-pecuaria-e-animais-de-fazenda',
         'kind': 'specific_function',
         'function': 'automation_deepening_more:rural_water_feed_stock_plan',
         'inputs': ['lotes de animais e peso médio',
                    'estoque de ração e água no cocho',
                    'calendário de vacinas do veterinário'],
         'checks': ['ração diária por lote calculada dos números declarados',
                    'dias de estoque de água e ração estimados',
                    'vacina só com veterinário responsável nomeado'],
         'approval_point': 'fazendeiro e veterinário aprovam manejo e vacinas',
         'professional_required': True,
         'stop_conditions': ['parar e chamar veterinário se houver animal '
                             'doente ou sem água',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Viveiro e hortifruti':
        {'area': 'Viveiro e hortifruti',
         'template_id': 'area-viveiro-e-hortifruti',
         'kind': 'specific_function',
         'function': 'automation_deepening:seedling_batch_traceability_plan',
         'inputs': ['bandejas de mudas por variedade e data de semeadura',
                    'germinação observada por bandeja',
                    'rega das manhãs quentes registrada'],
         'checks': ['lote de muda rastreável até a bandeja',
                    'muda fraca separada sem vender como boa',
                    'preço e quantidade conferidos antes da feira'],
         'approval_point': 'responsável pelo viveiro aprova lotes para venda',
         'professional_required': False,
         'stop_conditions': ['parar a venda do lote se houver praga ou doença '
                             'nas mudas',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Pesca e aquicultura':
        {'area': 'Pesca e aquicultura',
         'template_id': 'area-pesca-e-aquicultura',
         'kind': 'specific_function',
         'function': 'automation_area_batches:fish_aquaculture_tank_observation_log_plan',
         'inputs': ['tanques, espécie e peso médio dos peixes',
                    'temperatura e oxigênio da água medidos',
                    'ração oferecida por dia'],
         'checks': ['ração calculada pelo peso declarado sem exagerar',
                    'filtro e aerador com limpeza registrada',
                    'mortalidade anotada e mostrada ao técnico'],
         'approval_point': 'piscicultor e técnico responsável aprovam manejo '
                           'do tanque',
         'professional_required': True,
         'stop_conditions': ['parar e chamar técnico se os peixes boiarem ou a '
                             'água mudar de cor',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Saúde preventiva':
        {'area': 'Saúde preventiva',
         'template_id': 'area-saude-preventiva',
         'kind': 'specific_function',
         'function': 'automation_deepening:appointment_prep_checklist_plan',
         'inputs': ['consultas e exames marcados',
                    'pressão ou medidas anotadas em casa',
                    'dúvidas escritas para levar ao médico'],
         'checks': ['documentos e exames recentes separados',
                    'nenhum diagnóstico ou remédio sugerido pelo plano',
                    'lembrete de água e caminhada leve sem promessa de cura'],
         'approval_point': 'profissional de saúde nomeado orienta; pessoa '
                           'aprova os lembretes',
         'professional_required': True,
         'stop_conditions': ['parar e procurar atendimento se surgir sintoma '
                             'preocupante',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Farmácia e medicamentos':
        {'area': 'Farmácia e medicamentos',
         'template_id': 'area-farmacia-e-medicamentos',
         'kind': 'specific_function',
         'function': 'automation_deepening:medication_reminder_schedule_plan',
         'inputs': ['remédios prescritos com horário da receita',
                    'validade dos remédios da caixa de casa',
                    'ponto de coleta para vencidos'],
         'checks': ['lembrete nunca muda dose nem remédio',
                    'vencido separado para descarte no ponto de coleta',
                    'confirmação de tomada registrada pela pessoa'],
         'approval_point': 'médico ou farmacêutico nomeado responde pela '
                           'prescrição',
         'professional_required': True,
         'stop_conditions': ['parar e perguntar ao profissional se houver '
                             'dúvida de dose ou efeito',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Hospital e clínica':
        {'area': 'Hospital e clínica',
         'template_id': 'area-hospital-e-clinica',
         'kind': 'specific_function',
         'function': 'automation_deepening_next:clinic_appointment_queue_checklist_plan',
         'inputs': ['documentos de internação e exames',
                    'horário de visita e acompanhante',
                    'pertences do paciente na entrada e saída'],
         'checks': ['prioridade só a que o profissional já definiu',
                    'nenhuma triagem por sintoma no plano',
                    'pertences conferidos na alta com acompanhante'],
         'approval_point': 'equipe da clínica nomeada aprova fila e alta',
         'professional_required': True,
         'stop_conditions': ['parar e chamar a equipe se o paciente piorar ou '
                             'faltar documento essencial',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Bem-estar e saúde mental':
        {'area': 'Bem-estar e saúde mental',
         'template_id': 'area-bem-estar-e-saude-mental',
         'kind': 'specific_function',
         'function': 'automation_area_batches:mental_wellbeing_daily_routine_checklist_plan',
         'inputs': ['humor do dia nas palavras da pessoa',
                    'pausas de tela e horário de dormir',
                    'rede de apoio e contatos de confiança'],
         'checks': ['registro sem diagnóstico e sem julgamento',
                    'respiração calma só como pausa, não tratamento',
                    'profissional nomeado para quando a pessoa pedir ajuda'],
         'approval_point': 'pessoa aprova a própria rotina de bem-estar',
         'professional_required': True,
         'stop_conditions': ['parar e buscar ajuda profissional ou emergência '
                             'se houver risco para a pessoa',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Escola fundamental':
        {'area': 'Escola fundamental',
         'template_id': 'area-escola-fundamental',
         'kind': 'specific_function',
         'function': 'automation_deepening_next:school_attendance_followup_draft',
         'inputs': ['faltas e atrasos registrados pela escola',
                    'mochila e lancheira do dia seguinte',
                    'leitura diária de quinze minutos'],
         'checks': ['rascunho para a família sem expor a criança',
                    'motivo da falta só o que a família declarou',
                    'professor ou coordenação nomeados no acompanhamento'],
         'approval_point': 'escola e família aprovam o acompanhamento',
         'professional_required': True,
         'stop_conditions': ['parar se o recado puder expor ou punir a criança '
                             'publicamente',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Ensino médio e vestibular':
        {'area': 'Ensino médio e vestibular',
         'template_id': 'area-ensino-medio-e-vestibular',
         'kind': 'specific_function',
         'function': 'automation_classroom:student_progress_plan',
         'inputs': ['matérias e datas das provas',
                    'erros dos simulados por tema',
                    'tempo de estudo disponível por dia'],
         'checks': ['revisão focada nos temas com mais erros',
                    'redação semanal com tema atual',
                    'descanso e sono fora da conta de estudo'],
         'approval_point': 'estudante aprova o cronograma de revisão',
         'professional_required': False,
         'stop_conditions': ['parar e refazer o plano se a carga estiver '
                             'causando exaustão',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Universidade e pesquisa':
        {'area': 'Universidade e pesquisa',
         'template_id': 'area-universidade-e-pesquisa',
         'kind': 'specific_function',
         'function': 'automation_area_batches:university_research_deadline_reading_plan',
         'inputs': ['prazos de bolsas e disciplinas do semestre',
                    'artigos para leitura e resumo inicial',
                    'orientador e grupo de pesquisa'],
         'checks': ['resumo marcado como leitura inicial, não conclusão',
                    'citação conferida na fonte original',
                    'prazo de bolsa com documento exigido listado'],
         'approval_point': 'estudante e orientador aprovam cronograma e '
                           'entregas',
         'professional_required': False,
         'stop_conditions': ['parar se o resumo inventar resultado que o '
                             'artigo não mostra',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Idiomas e aprendizagem':
        {'area': 'Idiomas e aprendizagem',
         'template_id': 'area-idiomas-e-aprendizagem',
         'kind': 'specific_function',
         'function': 'automation_robots_transport_safety:real_life_language_lesson',
         'inputs': ['frases da vida real que a pessoa quer falar',
                    'palavras esquecidas dos cartões de revisão',
                    'tempo curto de prática por dia'],
         'checks': ['frase praticada com exemplo do dia a dia',
                    'revisão espaçada das palavras esquecidas',
                    'conversa simulada sem gravar ninguém sem permissão'],
         'approval_point': 'aprendiz aprova rotina e temas de conversa',
         'professional_required': False,
         'stop_conditions': ['parar se a tradução puder ofender ou mudar o '
                             'sentido combinado',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Acessibilidade: visão':
        {'area': 'Acessibilidade: visão',
         'template_id': 'area-acessibilidade-visao',
         'kind': 'specific_function',
         'function': 'automation_deepening:screen_reader_friendly_summary',
         'inputs': ['documento ou cardápio para ler em voz alta',
                    'obstáculos conhecidos do caminho',
                    'contraste e tamanho de letra preferidos'],
         'checks': ['resumo compatível com leitor de tela',
                    'descrição fiel sem inventar o que não está no papel',
                    'obstáculo avisado com referência do lugar'],
         'approval_point': 'pessoa com deficiência visual aprova formato e '
                           'rota',
         'professional_required': False,
         'stop_conditions': ['parar se a descrição estiver incerta e pedir '
                             'confirmação humana',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Acessibilidade: audição, mobilidade e cognição':
        {'area': 'Acessibilidade: audição, mobilidade e cognição',
         'template_id': 'area-acessibilidade-audicao-mobilidade-e-cognicao',
         'kind': 'specific_function',
         'function': 'automation_deepening:plain_language_rewrite_check',
         'inputs': ['recado ou documento para simplificar',
                    'forma preferida: legenda, Libras ou texto grande',
                    'rota e barreiras de mobilidade conhecidas'],
         'checks': ['texto em linguagem simples conferido',
                    'legenda fiel à conversa presencial',
                    'intérprete ou profissional nomeado quando necessário'],
         'approval_point': 'pessoa atendida aprova o formato de comunicação',
         'professional_required': True,
         'stop_conditions': ['parar se a simplificação mudar o sentido de um '
                             'direito ou dever',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Robôs em casa':
        {'area': 'Robôs em casa',
         'template_id': 'area-robos-em-casa',
         'kind': 'specific_function',
         'function': 'automation_robots_transport_safety:simulate_robot_2d_grid',
         'inputs': ['mapa simples dos cômodos em grade',
                    'tarefa simulada: aspirar, regar ou carregar leve',
                    'pontos de parada e pessoas na casa'],
         'checks': ['simulação para perto de pessoa ou pet',
                    'nenhum robô real se move por este plano',
                    'bateria e área proibida marcadas no mapa'],
         'approval_point': 'morador supervisor aprova a simulação e qualquer '
                           'teste real futuro',
         'professional_required': False,
         'stop_conditions': ['parar a simulação se alguém entrar na área '
                             'marcada',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Robôs na indústria e no trabalho':
        {'area': 'Robôs na indústria e no trabalho',
         'template_id': 'area-robos-na-industria-e-no-trabalho',
         'kind': 'specific_function',
         'function': 'automation_robot_control:profession_work_plan',
         'inputs': ['profissão e tarefa simulada do robô',
                    'célula ou área fechada de trabalho',
                    'peças, caixas ou ferramentas envolvidas'],
         'checks': ['plano só em simulação com supervisor nomeado',
                    'área de risco isolada no desenho',
                    'nenhuma máquina real comandada pelo plano'],
         'approval_point': 'responsável de segurança da fábrica aprova o plano '
                           'simulado',
         'professional_required': True,
         'stop_conditions': ['parar se faltar isolamento da área ou supervisor '
                             'nomeado',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Robôs na cidade e serviços públicos':
        {'area': 'Robôs na cidade e serviços públicos',
         'template_id': 'area-robos-na-cidade-e-servicos-publicos',
         'kind': 'specific_function',
         'function': 'automation_robots_transport_safety:beach_cleanup_robot_record',
         'inputs': ['praça, praia ou canteiro do serviço',
                    'tipo de lixo ou tarefa de zeladoria',
                    'horário de menor movimento declarado'],
         'checks': ['registro por tipo de resíduo recolhido em simulação',
                    'pedestre perto significa parada no plano',
                    'serviço público responsável nomeado'],
         'approval_point': 'órgão ou equipe da cidade aprova o plano de '
                           'zeladoria',
         'professional_required': False,
         'stop_conditions': ['parar se o local estiver cheio de pessoas ou '
                             'houver evento',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Drones civis':
        {'area': 'Drones civis',
         'template_id': 'area-drones-civis',
         'kind': 'specific_function',
         'function': 'automation_robot_control:drone_delivery_plan',
         'inputs': ['encomenda leve ou área de lavoura a observar',
                    'rota simulada e ponto de pouso',
                    'autorização e regras locais declaradas'],
         'checks': ['voo só planejado ou simulado, nunca comandado aqui',
                    'pessoa ou animal embaixo significa cancelar no plano',
                    'operador responsável nomeado'],
         'approval_point': 'operador autorizado aprova qualquer voo real fora '
                           'deste plano',
         'professional_required': True,
         'stop_conditions': ['parar se faltar autorização, houver vento forte '
                             'ou multidão embaixo',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Transporte público':
        {'area': 'Transporte público',
         'template_id': 'area-transporte-publico',
         'kind': 'specific_function',
         'function': 'automation_robots_transport_safety:talking_bus_stop_plan',
         'inputs': ['linha, ponto e horário do ônibus',
                    'fonte oficial de atraso ou obra',
                    'tempo de folga para baldeação'],
         'checks': ['aviso só com fonte oficial declarada',
                    'texto grande e voz no ponto planejado',
                    'rota alternativa comparada sem prometer horário'],
         'approval_point': 'passageiro aprova rota e horário de saída',
         'professional_required': False,
         'stop_conditions': ['parar de avisar se a fonte oficial estiver '
                             'desatualizada',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Mobilidade pessoal e trânsito':
        {'area': 'Mobilidade pessoal e trânsito',
         'template_id': 'area-mobilidade-pessoal-e-transito',
         'kind': 'specific_function',
         'function': 'automation_area_batches:personal_mobility_trip_checklist_plan',
         'inputs': ['trajeto de carro, bicicleta ou a pé',
                    'combustível e custo estimado da viagem',
                    'rodízio de placas e regras da cidade'],
         'checks': ['rota de bicicleta com rua calma preferida',
                    'custo calculado dos números declarados',
                    'celular fora da mão durante o trajeto'],
         'approval_point': 'condutor ou ciclista aprova rota e horário',
         'professional_required': False,
         'stop_conditions': ['parar o plano se houver interdição, chuva forte '
                             'ou cansaço ao dirigir',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Logística e entregas':
        {'area': 'Logística e entregas',
         'template_id': 'area-logistica-e-entregas',
         'kind': 'specific_function',
         'function': 'automation_deepening:delivery_route_batching_plan',
         'inputs': ['entregas do dia por bairro e endereço conferido',
                    'janelas de horário prometidas',
                    'veículo e capacidade de carga'],
         'checks': ['rota agrupada por bairro próximo',
                    'endereço conferido antes de sair',
                    'atraso avisado em rascunho para o dono aprovar'],
         'approval_point': 'responsável pelas entregas aprova rota e avisos',
         'professional_required': False,
         'stop_conditions': ['parar se endereço estiver incompleto ou carga '
                             'passar da capacidade',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Clima no dia a dia':
        {'area': 'Clima no dia a dia',
         'template_id': 'area-clima-no-dia-a-dia',
         'kind': 'specific_function',
         'function': 'automation_area_batches:daily_weather_outfit_walk_plan',
         'inputs': ['previsão do tempo de fonte declarada',
                    'roupa e compromisso do dia',
                    'caminhada ou trajeto planejado'],
         'checks': ['guarda-chuva lembrado só com previsão de chuva',
                    'sol forte evitado no horário da caminhada',
                    'mudança brusca de temperatura sinalizada'],
         'approval_point': 'pessoa aprova roupa e horário do trajeto',
         'professional_required': False,
         'stop_conditions': ['parar atividade ao ar livre se houver alerta '
                             'oficial de tempestade',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Desastres e emergência':
        {'area': 'Desastres e emergência',
         'template_id': 'area-desastres-e-emergencia',
         'kind': 'specific_function',
         'function': 'automation_robots_transport_safety:evacuation_drill_plan',
         'inputs': ['telefones úteis e ponto de encontro da família',
                    'documentos em pasta impermeável',
                    'rotas de saída da casa ou prédio'],
         'checks': ['simulado de evacuação com responsável nomeado',
                    'combinado sem sinal de celular registrado',
                    'nenhuma ordem de emergência inventada pelo plano'],
         'approval_point': 'defesa civil ou responsável local orienta; família '
                           'aprova o simulado',
         'professional_required': True,
         'stop_conditions': ['parar o simulado e seguir órgão oficial se '
                             'houver emergência real',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Água e energia em casa e no bairro':
        {'area': 'Água e energia em casa e no bairro',
         'template_id': 'area-agua-e-energia-em-casa-e-no-bairro',
         'kind': 'specific_function',
         'function': 'automation_deepening_next:home_water_energy_audit_plan',
         'inputs': ['contas de água e luz dos últimos meses',
                    'aparelhos e torneiras da casa',
                    'vazamento visível embaixo da pia'],
         'checks': ['consumo comparado semana a semana',
                    'vazamento sinalizado sem abrir parede',
                    'economia estimada sem promessa de valor'],
         'approval_point': 'morador aprova mudanças de hábito e reparos',
         'professional_required': False,
         'stop_conditions': ['parar e chamar encanador ou eletricista se '
                             'houver risco elétrico ou vazamento grande',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Dinheiro pessoal e família':
        {'area': 'Dinheiro pessoal e família',
         'template_id': 'area-dinheiro-pessoal-e-familia',
         'kind': 'specific_function',
         'function': 'automation_deepening:bill_due_date_calendar_plan',
         'inputs': ['gastos fixos e vencimentos do mês',
                    'limite de mercado definido pela família',
                    'pequenas despesas registradas'],
         'checks': ['vencimento lembrado antes do atraso',
                    'total fixo somado sem esconder parcela',
                    'nenhum pagamento feito pelo plano'],
         'approval_point': 'dono do dinheiro aprova cada pagamento fora do '
                           'plano',
         'professional_required': False,
         'stop_conditions': ['parar se a conta não for reconhecida pela '
                             'família',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Finanças do pequeno negócio':
        {'area': 'Finanças do pequeno negócio',
         'template_id': 'area-financas-do-pequeno-negocio',
         'kind': 'specific_function',
         'function': 'automation_deepening:cash_close_reconciliation_plan',
         'inputs': ['vendas do dia por forma de pagamento',
                    'caixa contado no fechamento',
                    'fornecedores e datas combinadas'],
         'checks': ['diferença de caixa mostrada sem acusar ninguém',
                    'margem do produto mais vendido calculada',
                    'pagamento a fornecedor só lembrado, nunca feito'],
         'approval_point': 'dono do negócio aprova fechamento e pagamentos',
         'professional_required': False,
         'stop_conditions': ['parar se faltar comprovante de venda ou sangria '
                             'não registrada',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Internet e segurança digital':
        {'area': 'Internet e segurança digital',
         'template_id': 'area-internet-e-seguranca-digital',
         'kind': 'specific_function',
         'function': 'automation_robots_transport_safety:strong_password_vault_guide',
         'inputs': ['contas importantes e aparelhos conectados',
                    'aplicativos para atualizar na semana',
                    'verificação em duas etapas ativada ou não'],
         'checks': ['senha forte e diferente por conta, guardada em cofre',
                    'código de verificação nunca compartilhado',
                    'aparelho desconhecido sinalizado para o dono'],
         'approval_point': 'dono das contas aprova cada mudança de segurança',
         'professional_required': False,
         'stop_conditions': ['parar e trocar senha se houver acesso '
                             'desconhecido confirmado',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Privacidade e dados':
        {'area': 'Privacidade e dados',
         'template_id': 'area-privacidade-e-dados',
         'kind': 'specific_function',
         'function': 'automation_area_batches:privacy_data_sharing_review_plan',
         'inputs': ['fotos e publicações para revisar',
                    'quem pode ver cada publicação',
                    'consentimentos de uso de imagem registrados'],
         'checks': ['endereço e placa fora da foto postada',
                    'publicação antiga revisada com a pessoa',
                    'dado pessoal apagado só com decisão do dono'],
         'approval_point': 'dono dos dados aprova o que fica público',
         'professional_required': True,
         'stop_conditions': ['parar se a foto mostrar criança ou endereço sem '
                             'consentimento',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Línguas, cultura e migrantes':
        {'area': 'Línguas, cultura e migrantes',
         'template_id': 'area-linguas-cultura-e-migrantes',
         'kind': 'specific_function',
         'function': 'automation_robots_transport_safety:emergency_phrases_local',
         'inputs': ['cidade nova e língua local',
                    'frases essenciais de chegada e emergência',
                    'documentos para traduzir antes de viajar'],
         'checks': ['frase de emergência conferida com falante ou fonte '
                    'confiável',
                    'documento traduzido por profissional quando exigido',
                    'prática diária curta registrada'],
         'approval_point': 'pessoa migrante aprova frases e documentos',
         'professional_required': True,
         'stop_conditions': ['parar se a tradução de documento oficial não for '
                             'juramentada quando exigida',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Contextos do mundo (países e regiões)':
        {'area': 'Contextos do mundo (países e regiões)',
         'template_id': 'area-contextos-do-mundo-paises-e-regioes',
         'kind': 'specific_function',
         'function': 'automation_area_batches:world_contexts_local_adaptation_plan',
         'inputs': ['país ou região e estação do ano',
                    'risco local: monção, inverno rigoroso ou deserto',
                    'documentos e suprimentos para guardar secos ou aquecidos'],
         'checks': ['plano adaptado ao clima declarado, sem copiar outro país',
                    'água, sombra e pausa programadas em rota seca',
                    'orientação local oficial nomeada'],
         'approval_point': 'responsável local ou guia nomeado aprova o plano',
         'professional_required': True,
         'stop_conditions': ['parar se houver alerta oficial local ou falta de '
                             'água na rota',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Profissões: construção, limpeza e manutenção':
        {'area': 'Profissões: construção, limpeza e manutenção',
         'template_id': 'area-profissoes-construcao-limpeza-e-manutencao',
         'kind': 'specific_function',
         'function': 'automation_deepening_next:tool_library_repair_workshop_plan',
         'inputs': ['ferramentas disponíveis e estado de cada uma',
                    'obra pequena ou manutenção do dia',
                    'fotos de antes e depois da reforma'],
         'checks': ['ferramenta emprestada com devolução registrada',
                    'material de pintura calculado da área declarada',
                    'trabalho estrutural ou elétrico fora do plano comum'],
         'approval_point': 'profissional responsável aprova obra e uso de '
                           'ferramenta elétrica',
         'professional_required': True,
         'stop_conditions': ['parar se a ferramenta estiver danificada ou '
                             'faltar proteção',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Profissões: comércio, beleza, hotelaria e serviços':
        {'area': 'Profissões: comércio, beleza, hotelaria e serviços',
         'template_id': 'area-profissoes-comercio-beleza-hotelaria-e-servicos',
         'kind': 'specific_function',
         'function': 'automation_deepening:supplier_restock_order_draft',
         'inputs': ['estoque de produtos do salão, loja ou hotel',
                    'fornecedor e prazo de entrega',
                    'clientes fiéis e aniversários para lembrar'],
         'checks': ['pedido ao fornecedor só em rascunho para aprovar',
                    'abertura da loja conferida item a item',
                    'lembrete ao cliente sem mensagem automática'],
         'approval_point': 'dono do negócio aprova pedido e atendimento',
         'professional_required': False,
         'stop_conditions': ['parar se o fornecedor mudar preço sem avisar o '
                             'dono',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Comunidade, bairro e voluntariado':
        {'area': 'Comunidade, bairro e voluntariado',
         'template_id': 'area-comunidade-bairro-e-voluntariado',
         'kind': 'specific_function',
         'function': 'automation_robots_transport_safety:community_support_map',
         'inputs': ['pontos de coleta e apoio do bairro',
                    'voluntários disponíveis no fim de semana',
                    'praça ou local do mutirão'],
         'checks': ['ponto de apoio só entra confirmado',
                    'mutirão com luva, água e responsável nomeado',
                    'voluntário escalado sem expor telefone publicamente'],
         'approval_point': 'coordenador do bairro aprova mapa e mutirão',
         'professional_required': False,
         'stop_conditions': ['parar o mutirão se houver risco no local ou '
                             'chuva forte',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Serviços públicos e cidadania':
        {'area': 'Serviços públicos e cidadania',
         'template_id': 'area-servicos-publicos-e-cidadania',
         'kind': 'specific_function',
         'function': 'automation_area_batches:public_services_citizenship_deadline_plan',
         'inputs': ['documento a renovar e órgão responsável',
                    'protocolos de atendimentos anteriores',
                    'impostos e taxas com vencimento anual'],
         'checks': ['lista de documentos conferida na fonte oficial',
                    'protocolo registrado com data e órgão',
                    'nenhum dado pessoal enviado pelo plano'],
         'approval_point': 'cidadão aprova e faz o atendimento no órgão',
         'professional_required': False,
         'stop_conditions': ['parar se o site não for o oficial do órgão '
                             'público',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Meio ambiente e natureza':
        {'area': 'Meio ambiente e natureza',
         'template_id': 'area-meio-ambiente-e-natureza',
         'kind': 'specific_function',
         'function': 'automation_area_batches:environment_home_habits_observation_plan',
         'inputs': ['consumo de energia e água do mês',
                    'lixo reciclável separado em casa',
                    'plástico das compras do mercado'],
         'checks': ['separação do reciclável conferida por tipo',
                    'redução de plástico medida nas compras',
                    'nenhuma promessa de salvar o planeta sozinho'],
         'approval_point': 'morador ou grupo aprova hábitos e mutirões',
         'professional_required': False,
         'stop_conditions': ['parar se o resíduo for perigoso e exigir coleta '
                             'especial',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Esporte, lazer e turismo':
        {'area': 'Esporte, lazer e turismo',
         'template_id': 'area-esporte-lazer-e-turismo',
         'kind': 'specific_function',
         'function': 'automation_area_batches:sport_leisure_tourism_activity_checklist_plan',
         'inputs': ['treino de corrida ou esporte da semana',
                    'mochila de trilha e destino',
                    'partidas e horários com amigos'],
         'checks': ['carga de treino gradual para iniciante',
                    'água, protetor e rota da trilha conferidos',
                    'dor ou lesão fora do plano de treino'],
         'approval_point': 'praticante aprova treino; profissional nomeado se '
                           'houver lesão',
         'professional_required': True,
         'stop_conditions': ['parar o treino se houver dor, tontura ou calor '
                             'extremo',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Cultura, mídia e criação':
        {'area': 'Cultura, mídia e criação',
         'template_id': 'area-cultura-midia-e-criacao',
         'kind': 'specific_function',
         'function': 'automation_area_batches:culture_media_creation_rights_draft_plan',
         'inputs': ['roteiro de curta ou ideia de criação',
                    'livros lidos e clube de leitura',
                    'direitos de imagem e música declarados'],
         'checks': ['roteiro em rascunho sem copiar obra alheia',
                    'clube com data e livro combinados',
                    'crédito de autor registrado'],
         'approval_point': 'criador aprova roteiro e publicação fora do plano',
         'professional_required': False,
         'stop_conditions': ['parar se faltar permissão para usar imagem ou '
                             'música de outra pessoa',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Demo, testes e qualidade do projeto':
        {'area': 'Demo, testes e qualidade do projeto',
         'template_id': 'area-demo-testes-e-qualidade-do-projeto',
         'kind': 'specific_function',
         'function': 'automation_pilot_kits:shadow_pilot_checklist',
         'inputs': ['aparelho antigo para testar a demo',
                    'telas e textos para revisar ortografia',
                    'leitor de tela e acessibilidade a conferir'],
         'checks': ['erro encontrado registrado com tela e passo',
                    'piloto em modo sombra sem ação real',
                    'testador sabe parar e relatar problema'],
         'approval_point': 'responsável pelo projeto aprova correções antes de '
                           'publicar',
         'professional_required': False,
         'stop_conditions': ['parar o teste se a demo pedir dado pessoal real',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Divulgação e comunidade do projeto':
        {'area': 'Divulgação e comunidade do projeto',
         'template_id': 'area-divulgacao-e-comunidade-do-projeto',
         'kind': 'specific_function',
         'function': 'automation_community:outreach_calendar',
         'inputs': ['escolas e comunidades já contatadas',
                    'perguntas recebidas nas redes sociais',
                    'data do último contato com cada grupo'],
         'checks': ['mesmo grupo só contatado de novo após o prazo combinado',
                    'resposta acolhedora em rascunho para aprovar',
                    'nenhuma mensagem enviada pelo plano'],
         'approval_point': 'responsável pelo projeto aprova texto e destino',
         'professional_required': False,
         'stop_conditions': ['parar se o grupo proibir divulgação nas regras '
                             'dele',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Segurança, limites e recusas protetivas':
        {'area': 'Segurança, limites e recusas protetivas',
         'template_id': 'area-seguranca-limites-e-recusas-protetivas',
         'kind': 'specific_function',
         'function': 'automation_decision:robust_refusal_check',
         'inputs': ['pedido recebido para avaliar',
                    'arquivos importantes antes de apagar',
                    'texto com possível dado pessoal exposto'],
         'checks': ['pedido perigoso recusado mesmo disfarçado',
                    'apagar exige confirmação humana separada',
                    'dado pessoal mascarado antes de registrar'],
         'approval_point': 'humano responsável aprova qualquer exceção segura '
                           'e legal',
         'professional_required': False,
         'stop_conditions': ['parar sempre diante de arma, guerra, destruição '
                             'em massa ou crime',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Moradia, aluguel e condomínio':
        {'area': 'Moradia, aluguel e condomínio',
         'template_id': 'area-moradia-aluguel-e-condominio',
         'kind': 'specific_function',
         'function': 'automation_deepening_more:condo_maintenance_reserve_plan',
         'inputs': ['aluguel, taxas e condomínio mensais',
                    'vistoria de entrada do imóvel',
                    'assembleias e pautas do condomínio'],
         'checks': ['custo total comparado sem taxa escondida',
                    'foto e estado do imóvel registrados na entrada',
                    'reserva de manutenção calculada dos valores declarados'],
         'approval_point': 'morador ou síndico aprova gastos e pauta',
         'professional_required': False,
         'stop_conditions': ['parar se o contrato tiver cláusula que o morador '
                             'não entendeu',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Veículos próprios e manutenção':
        {'area': 'Veículos próprios e manutenção',
         'template_id': 'area-veiculos-proprios-e-manutencao',
         'kind': 'specific_function',
         'function': 'automation_robots_transport_safety:vehicle_service_plan',
         'inputs': ['quilometragem e última revisão do veículo',
                    'consumo de combustível por trajeto',
                    'viagem longa planejada'],
         'checks': ['revisão lembrada por tempo e quilometragem',
                    'pneu, freio e luzes conferidos visualmente',
                    'serviço mecânico só com oficina nomeada'],
         'approval_point': 'dono do veículo aprova revisão e viagem',
         'professional_required': True,
         'stop_conditions': ['parar a viagem se houver luz de alerta, freio '
                             'estranho ou pneu gasto',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Festas, casamentos e eventos familiares':
        {'area': 'Festas, casamentos e eventos familiares',
         'template_id': 'area-festas-casamentos-e-eventos-familiares',
         'kind': 'specific_function',
         'function': 'automation_deepening_next:community_event_logistics_plan',
         'inputs': ['convidados confirmados e restrições alimentares',
                    'orçamento por convidado',
                    'fornecedores e cronograma do dia'],
         'checks': ['capacidade do local respeitada no plano',
                    'restrição alimentar passada à cozinha com consentimento',
                    'voluntário ou equipe por tarefa nomeados'],
         'approval_point': 'organizador da festa aprova orçamento e cronograma',
         'professional_required': False,
         'stop_conditions': ['parar se o local não comportar os convidados com '
                             'segurança',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Gestação, bebês e primeira infância':
        {'area': 'Gestação, bebês e primeira infância',
         'template_id': 'area-gestacao-bebes-e-primeira-infancia',
         'kind': 'specific_function',
         'function': 'automation_area_batches:pregnancy_baby_care_reminder_log_plan',
         'inputs': ['consultas de pré-natal marcadas',
                    'mala da maternidade por itens essenciais',
                    'mamadas e fraldas registradas para o pediatra'],
         'checks': ['lembrete sem orientar sintoma ou remédio',
                    'registro mostrado ao pediatra na consulta',
                    'acompanhante e transporte da maternidade combinados'],
         'approval_point': 'obstetra ou pediatra nomeado orienta; família '
                           'aprova lembretes',
         'professional_required': True,
         'stop_conditions': ['parar e procurar atendimento se houver '
                             'sangramento, dor forte ou febre do bebê',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Doenças crônicas e acompanhamento supervisionado':
        {'area': 'Doenças crônicas e acompanhamento supervisionado',
         'template_id': 'area-doencas-cronicas-e-acompanhamento-supervisionado',
         'kind': 'specific_function',
         'function': 'automation_health_school_access:followup_exam_reminder_plan',
         'inputs': ['pressão ou glicemia anotadas com horário',
                    'exames periódicos orientados pelo médico',
                    'remédios prescritos em uso'],
         'checks': ['diário organizado para levar ao médico',
                    'preparo de exame só o que o serviço informou',
                    'nenhuma mudança de dose sugerida pelo plano'],
         'approval_point': 'médico responsável nomeado orienta o '
                           'acompanhamento',
         'professional_required': True,
         'stop_conditions': ['parar e procurar atendimento se a medida vier '
                             'com sintoma preocupante',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Reabilitação e fisioterapia supervisionada':
        {'area': 'Reabilitação e fisioterapia supervisionada',
         'template_id': 'area-reabilitacao-e-fisioterapia-supervisionada',
         'kind': 'specific_function',
         'function': 'automation_area_batches:rehabilitation_prescribed_exercise_log_plan',
         'inputs': ['exercícios prescritos pelo fisioterapeuta',
                    'dor antes e depois da sessão registrada',
                    'barreiras de acessibilidade da casa'],
         'checks': ['exercício só o prescrito, sem aumentar carga por conta '
                    'própria',
                    'dor anotada para mostrar ao fisioterapeuta',
                    'apoio e corrimão conferidos no trajeto'],
         'approval_point': 'fisioterapeuta nomeado aprova exercícios e '
                           'evolução',
         'professional_required': True,
         'stop_conditions': ['parar o exercício se a dor aumentar ou houver '
                             'tontura',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Saúde do trabalhador e ergonomia':
        {'area': 'Saúde do trabalhador e ergonomia',
         'template_id': 'area-saude-do-trabalhador-e-ergonomia',
         'kind': 'specific_function',
         'function': 'automation_area_batches:worker_ergonomics_workstation_check_plan',
         'inputs': ['estação de trabalho: cadeira, tela e teclado',
                    'pausas e sintomas de esforço repetitivo',
                    'ginástica laboral oferecida pela empresa'],
         'checks': ['altura da tela e apoio dos pés conferidos',
                    'pausa registrada sem punir o trabalhador',
                    'profissional habilitado nomeado para avaliar posto'],
         'approval_point': 'empresa e profissional de saúde do trabalho '
                           'aprovam ajustes',
         'professional_required': True,
         'stop_conditions': ['parar e procurar avaliação se houver dor '
                             'persistente ou formigamento',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Indústria de alimentos e qualidade':
        {'area': 'Indústria de alimentos e qualidade',
         'template_id': 'area-industria-de-alimentos-e-qualidade',
         'kind': 'specific_function',
         'function': 'automation_area_batches:food_industry_batch_quality_log_plan',
         'inputs': ['lotes produzidos e ingredientes usados',
                    'temperatura de câmaras e freezers',
                    'boas práticas da produção do dia'],
         'checks': ['lote rastreável até o ingrediente',
                    'temperatura da câmara fora da faixa vira alerta ao '
                    'responsável técnico',
                    'produto vencido fora da produção e da venda'],
         'approval_point': 'responsável técnico de alimentos nomeado aprova a '
                           'produção',
         'professional_required': True,
         'stop_conditions': ['parar a linha planejada se faltar higiene, água '
                             'ou refrigeração',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Têxtil, confecção e moda sustentável':
        {'area': 'Têxtil, confecção e moda sustentável',
         'template_id': 'area-textil-confeccao-e-moda-sustentavel',
         'kind': 'specific_function',
         'function': 'automation_area_batches:textile_garment_cutting_waste_plan',
         'inputs': ['tecidos por composição e metragem',
                    'peças e tamanhos a cortar',
                    'sobras de tecido para reaproveitar'],
         'checks': ['tecido por peça calculado antes do corte',
                    'costura conferida antes da entrega',
                    'sobra registrada para reaproveito, não lixo automático'],
         'approval_point': 'costureira ou oficina aprova corte e qualidade',
         'professional_required': False,
         'stop_conditions': ['parar o corte se a medida do molde não bater com '
                             'o tecido',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Reciclagem e economia circular':
        {'area': 'Reciclagem e economia circular',
         'template_id': 'area-reciclagem-e-economia-circular',
         'kind': 'specific_function',
         'function': 'automation_deepening_next:recycling_collection_schedule_plan',
         'inputs': ['materiais recicláveis separados por tipo',
                    'peso de papelão, vidro e metal',
                    'pontos de coleta e compradores do bairro'],
         'checks': ['coleta agendada conforme enchimento dos recipientes',
                    'preço por quilo comparado com data',
                    'material perigoso fora da coleta comum'],
         'approval_point': 'responsável pela coleta aprova dia e destino',
         'professional_required': False,
         'stop_conditions': ['parar se o material estiver contaminado ou for '
                             'resíduo perigoso',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Energia solar, baterias e eficiência':
        {'area': 'Energia solar, baterias e eficiência',
         'template_id': 'area-energia-solar-baterias-e-eficiencia',
         'kind': 'specific_function',
         'function': 'automation_area_batches:solar_battery_generation_observation_plan',
         'inputs': ['conta de luz e consumo mensal',
                    'geração solar diária e mensal registrada',
                    'painéis e bateria instalados'],
         'checks': ['retorno estimado sem promessa de economia',
                    'limpeza e inspeção só visual, sem subir no telhado',
                    'instalação elétrica só com profissional nomeado'],
         'approval_point': 'eletricista ou instalador nomeado aprova qualquer '
                           'mexida elétrica',
         'professional_required': True,
         'stop_conditions': ['parar se houver fio exposto, cheiro de queimado '
                             'ou bateria inchada',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Saneamento, água e resíduos municipais':
        {'area': 'Saneamento, água e resíduos municipais',
         'template_id': 'area-saneamento-agua-e-residuos-municipais',
         'kind': 'specific_function',
         'function': 'automation_area_batches:municipal_sanitation_report_draft_plan',
         'inputs': ['vazamentos na rua e bueiros entupidos do bairro',
                    'caixa de gordura de restaurantes',
                    'protocolos abertos no órgão responsável'],
         'checks': ['problema registrado com rua e referência, sem expor '
                    'morador',
                    'mapa de bueiros atualizado por relato confirmado',
                    'resposta do órgão acompanhada por protocolo'],
         'approval_point': 'morador ou associação aprova o relato ao órgão',
         'professional_required': False,
         'stop_conditions': ['parar e avisar órgão oficial se houver esgoto a '
                             'céu aberto perto de escola',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Portos, aeroportos e terminais de transporte':
        {'area': 'Portos, aeroportos e terminais de transporte',
         'template_id': 'area-portos-aeroportos-e-terminais-de-transporte',
         'kind': 'specific_function',
         'function': 'automation_area_batches:ports_airports_terminal_trip_checklist_plan',
         'inputs': ['documentos para viagem aérea ou de ônibus',
                    'atrasos e conexões registrados',
                    'necessidade de acessibilidade no terminal'],
         'checks': ['documento conferido antes de sair de casa',
                    'atraso registrado para pedido de reembolso',
                    'rota acessível do terminal planejada com folga'],
         'approval_point': 'viajante aprova documentos e horário de chegada',
         'professional_required': False,
         'stop_conditions': ['parar se documento estiver vencido ou nome '
                             'diferente da passagem',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Ferrovias, metrô e mobilidade urbana':
        {'area': 'Ferrovias, metrô e mobilidade urbana',
         'template_id': 'area-ferrovias-metro-e-mobilidade-urbana',
         'kind': 'specific_function',
         'function': 'automation_area_batches:rail_metro_urban_route_plan',
         'inputs': ['trajeto combinando metrô e ônibus',
                    'lotação por horário da estação',
                    'obras e interdições de fonte oficial'],
         'checks': ['baldeação com tempo de folga',
                    'aviso de obra só de fonte oficial',
                    'rota alternativa em horário de pico comparada'],
         'approval_point': 'passageiro aprova trajeto e horário',
         'professional_required': False,
         'stop_conditions': ['parar de indicar a linha se a fonte oficial '
                             'anunciar interdição',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Telecomunicações e redes locais':
        {'area': 'Telecomunicações e redes locais',
         'template_id': 'area-telecomunicacoes-e-redes-locais',
         'kind': 'specific_function',
         'function': 'automation_area_batches:telecom_local_network_observation_plan',
         'inputs': ['plano de internet e velocidade medida',
                    'quedas de conexão por horário',
                    'roteador e aparelhos conectados em casa'],
         'checks': ['velocidade medida comparada com o plano contratado',
                    'senha do roteador forte e guardada em cofre',
                    'queda registrada para reclamar com protocolo'],
         'approval_point': 'dono da rede aprova troca de plano e de senha',
         'professional_required': False,
         'stop_conditions': ['parar se aparelho desconhecido aparecer '
                             'conectado à rede',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Bibliotecas, museus e arquivos':
        {'area': 'Bibliotecas, museus e arquivos',
         'template_id': 'area-bibliotecas-museus-e-arquivos',
         'kind': 'specific_function',
         'function': 'automation_deepening_next:library_lending_overdue_plan',
         'inputs': ['livros e itens do acervo catalogados',
                    'empréstimos e devoluções com datas',
                    'fotos e documentos para conservar'],
         'checks': ['atraso calculado sem expor o leitor publicamente',
                    'acervo fotográfico longe de umidade e sol',
                    'item raro só manuseado com responsável presente'],
         'approval_point': 'bibliotecário ou responsável pelo acervo aprova '
                           'empréstimos',
         'professional_required': False,
         'stop_conditions': ['parar o empréstimo se o item estiver danificado '
                             'ou for peça única',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Cooperativas e associações':
        {'area': 'Cooperativas e associações',
         'template_id': 'area-cooperativas-e-associacoes',
         'kind': 'specific_function',
         'function': 'automation_area_batches:cooperative_assembly_minutes_cost_share_plan',
         'inputs': ['associados presentes e pauta da reunião',
                    'votações e decisões registradas',
                    'rateio de custos entre cooperados'],
         'checks': ['ata simples lida e aprovada pelos presentes',
                    'voto contado sem expor quem votou contra',
                    'rateio somado confere com o custo total'],
         'approval_point': 'assembleia da cooperativa aprova ata e rateio',
         'professional_required': False,
         'stop_conditions': ['parar a votação se não houver quórum previsto no '
                             'estatuto',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Seguros e proteção familiar planejada':
        {'area': 'Seguros e proteção familiar planejada',
         'template_id': 'area-seguros-e-protecao-familiar-planejada',
         'kind': 'specific_function',
         'function': 'automation_area_batches:insurance_family_protection_policy_review_plan',
         'inputs': ['bens da casa inventariados com fotos',
                    'coberturas e exclusões das apólices comparadas',
                    'documentos para acionar sinistro'],
         'checks': ['exclusão lida antes de assinar, sem letra miúda escondida',
                    'inventário guardado fora de casa também',
                    'corretor ou seguradora nomeados para dúvidas'],
         'approval_point': 'família aprova contratação; profissional nomeado '
                           'explica a apólice',
         'professional_required': True,
         'stop_conditions': ['parar se a cobertura prometida não estiver '
                             'escrita na apólice',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Imóveis, compra e venda planejada':
        {'area': 'Imóveis, compra e venda planejada',
         'template_id': 'area-imoveis-compra-e-venda-planejada',
         'kind': 'specific_function',
         'function': 'automation_area_batches:real_estate_purchase_sale_checklist_plan',
         'inputs': ['preço, impostos e taxas do imóvel',
                    'documentos do imóvel usado',
                    'visitas com critérios iguais de comparação'],
         'checks': ['custo total somado além do preço anunciado',
                    'documento conferido em cartório ou com advogado',
                    'visita registrada sem pressa de fechar'],
         'approval_point': 'comprador aprova; advogado ou corretor nomeado '
                           'confere documentos',
         'professional_required': True,
         'stop_conditions': ['parar a compra se houver dívida ou documento '
                             'faltando do imóvel',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Recursos humanos de pequenas equipes':
        {'area': 'Recursos humanos de pequenas equipes',
         'template_id': 'area-recursos-humanos-de-pequenas-equipes',
         'kind': 'specific_function',
         'function': 'automation_area_batches:small_team_hr_schedule_records_plan',
         'inputs': ['funcionário novo e documentos de admissão',
                    'férias, folgas e banco de horas da equipe',
                    'horas trabalhadas registradas'],
         'checks': ['admissão conferida item a item',
                    'férias planejadas sem deixar a equipe descoberta',
                    'hora extra registrada e mostrada ao funcionário'],
         'approval_point': 'gestor aprova escala; contador nomeado confere '
                           'obrigações',
         'professional_required': True,
         'stop_conditions': ['parar se o registro de horas não bater com o '
                             'combinado',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Vendas online e marketplaces':
        {'area': 'Vendas online e marketplaces',
         'template_id': 'area-vendas-online-e-marketplaces',
         'kind': 'specific_function',
         'function': 'automation_home_shop_field_money:shop_showcase',
         'inputs': ['produtos com foto real e medidas',
                    'pedidos, envios e devoluções online',
                    'taxas do marketplace por categoria'],
         'checks': ['anúncio sem foto enganosa nem medida inventada',
                    'estoque da vitrine confere com o estoque real',
                    'taxa descontada antes de anunciar o lucro'],
         'approval_point': 'vendedor aprova anúncio, preço e envio',
         'professional_required': False,
         'stop_conditions': ['parar a venda se o produto acabar ou a foto não '
                             'for do item real',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Fotografia, vídeo e design autônomos':
        {'area': 'Fotografia, vídeo e design autônomos',
         'template_id': 'area-fotografia-video-e-design-autonomos',
         'kind': 'specific_function',
         'function': 'automation_area_batches:photography_video_design_job_checklist_plan',
         'inputs': ['equipamento do ensaio fotográfico',
                    'contratos e direitos de imagem consentidos',
                    'arquivos de clientes para backup'],
         'checks': ['equipamento conferido antes de sair',
                    'imagem só usada com consentimento registrado',
                    'backup em dois lugares antes de apagar cartão'],
         'approval_point': 'fotógrafo e cliente aprovam contrato e entrega',
         'professional_required': False,
         'stop_conditions': ['parar o ensaio se faltar consentimento de quem '
                             'será fotografado',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Música, artes cênicas e produção cultural':
        {'area': 'Música, artes cênicas e produção cultural',
         'template_id': 'area-musica-artes-cenicas-e-producao-cultural',
         'kind': 'specific_function',
         'function': 'automation_deepening_next:music_art_class_schedule_plan',
         'inputs': ['ensaios de banda ou teatro e horários',
                    'repertório e direitos autorais declarados',
                    'palco, som e luz do espetáculo'],
         'checks': ['conflito de horário de ensaio sinalizado',
                    'sala ocupada dentro da capacidade combinada',
                    'direito autoral registrado antes de apresentar'],
         'approval_point': 'professor ou diretor aprova cronograma e '
                           'repertório',
         'professional_required': False,
         'stop_conditions': ['parar o ensaio se o som estiver alto demais para '
                             'o local',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Apicultura, polinizadores e agrofloresta':
        {'area': 'Apicultura, polinizadores e agrofloresta',
         'template_id': 'area-apicultura-polinizadores-e-agrofloresta',
         'kind': 'specific_function',
         'function': 'automation_area_batches:beekeeping_pollinators_agroforestry_plan',
         'inputs': ['colmeias, rainha e postura observada',
                    'floradas da região por época',
                    'proteção para visita ao apiário'],
         'checks': ['visita só com roupa de proteção completa',
                    'florada registrada sem colher mel em excesso',
                    'vizinho avisado antes de abrir colmeia'],
         'approval_point': 'apicultor responsável nomeado aprova manejo das '
                           'colmeias',
         'professional_required': True,
         'stop_conditions': ['parar a visita se houver enxame agitado ou '
                             'pessoa alérgica perto',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Veterinária preventiva e bem-estar animal':
        {'area': 'Veterinária preventiva e bem-estar animal',
         'template_id': 'area-veterinaria-preventiva-e-bem-estar-animal',
         'kind': 'specific_function',
         'function': 'automation_area_batches:preventive_veterinary_wellbeing_plan',
         'inputs': ['vacinas e vermífugos orientados pelo veterinário',
                    'peso e alimentação dos animais',
                    'transporte seguro planejado'],
         'checks': ['calendário só o que o veterinário orientou',
                    'peso anotado sem mudar ração por conta própria',
                    'caixa de transporte ventilada e firme'],
         'approval_point': 'veterinário nomeado aprova prevenção e transporte',
         'professional_required': True,
         'stop_conditions': ['parar e chamar veterinário se o animal adoecer '
                             'ou se machucar',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Robôs subaquáticos, espaciais e ambientes extremos':
        {'area': 'Robôs subaquáticos, espaciais e ambientes extremos',
         'template_id': 'area-robos-subaquaticos-espaciais-e-ambientes-extremos',
         'kind': 'specific_function',
         'function': 'automation_area_batches:extreme_environment_robots_simulation_plan',
         'inputs': ['missão simulada: represa, tubulação ou espaço confinado',
                    'mapa e obstáculos do ambiente extremo',
                    'equipe e janela de comunicação simuladas'],
         'checks': ['missão só simulada, sem robô real comandado',
                    'perda de comunicação significa parada no plano',
                    'especialista do ambiente nomeado'],
         'approval_point': 'especialista responsável aprova a simulação',
         'professional_required': True,
         'stop_conditions': ['parar a simulação se faltar plano de resgate ou '
                             'comunicação',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Cidades inteligentes e dados abertos':
        {'area': 'Cidades inteligentes e dados abertos',
         'template_id': 'area-cidades-inteligentes-e-dados-abertos',
         'kind': 'specific_function',
         'function': 'automation_area_batches:smart_cities_open_data_plan',
         'inputs': ['problemas urbanos relatados por moradores',
                    'protocolos de zeladoria municipal',
                    'indicadores de bairro de dados abertos'],
         'checks': ['relato sem expor dado pessoal do morador',
                    'protocolo de zeladoria acompanhado até a resposta',
                    'comparação de bairro com fonte e data citadas'],
         'approval_point': 'morador ou associação aprova o relato público',
         'professional_required': False,
         'stop_conditions': ['parar se o dado aberto puder identificar uma '
                             'pessoa',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Turismo, viagens e hospedagem familiar':
        {'area': 'Turismo, viagens e hospedagem familiar',
         'template_id': 'area-turismo-viagens-e-hospedagem-familiar',
         'kind': 'specific_function',
         'function': 'automation_deepening_more:trip_budget_itinerary_plan',
         'inputs': ['roteiro familiar e dias de viagem',
                    'mala das crianças e documentos',
                    'passaportes e validade conferidos'],
         'checks': ['orçamento por pessoa e por dia somado',
                    'documento vencido sinalizado antes de reservar',
                    'hospedagem conferida com endereço e cancelamento'],
         'approval_point': 'família aprova roteiro, orçamento e reservas fora '
                           'do plano',
         'professional_required': False,
         'stop_conditions': ['parar a reserva se documento estiver vencido ou '
                             'preço mudar',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Esportes amadores e ligas de bairro':
        {'area': 'Esportes amadores e ligas de bairro',
         'template_id': 'area-esportes-amadores-e-ligas-de-bairro',
         'kind': 'specific_function',
         'function': 'automation_deepening_next:amateur_sports_training_load_checklist_plan',
         'inputs': ['treinos semanais do time do bairro',
                    'material do jogo de domingo',
                    'quadra e horário reservados'],
         'checks': ['minutos de treino somados sem exagero de carga',
                    'material conferido antes do jogo',
                    'dor ou lesão fora do plano e com profissional nomeado'],
         'approval_point': 'treinador ou responsável do time aprova treinos',
         'professional_required': True,
         'stop_conditions': ['parar o treino se jogador sentir dor ou faltar '
                             'água e sombra',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Construção: pedreiro, eletricista e encanador':
        {'area': 'Construção: pedreiro, eletricista e encanador',
         'template_id': 'area-construcao-pedreiro-eletricista-e-encanador',
         'kind': 'specific_function',
         'function': 'automation_deepening_more:construction_material_estimate_plan',
         'inputs': ['medidas da parede ou reforma do banheiro',
                    'material e preço por unidade',
                    'ferramentas do pedreiro para obra pequena'],
         'checks': ['material estimado da área declarada, com sobra combinada',
                    'viga, coluna e laje fora da estimativa comum',
                    'eletricista ou encanador nomeado para sua parte'],
         'approval_point': 'engenheiro ou profissional nomeado aprova parte '
                           'estrutural e elétrica',
         'professional_required': True,
         'stop_conditions': ['parar a obra planejada se aparecer trinca '
                             'estrutural ou fio exposto',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Beleza: salão, barbearia e estética':
        {'area': 'Beleza: salão, barbearia e estética',
         'template_id': 'area-beleza-salao-barbearia-e-estetica',
         'kind': 'specific_function',
         'function': 'automation_deepening_more:salon_appointment_no_show_plan',
         'inputs': ['agenda do salão da semana',
                    'materiais de manicure e cores procuradas',
                    'clientes e horários marcados'],
         'checks': ['conflito de horário sinalizado antes de confirmar',
                    'estoque de esmalte conferido por cor',
                    'falta de cliente registrada sem punição automática'],
         'approval_point': 'dono do salão aprova agenda e compras',
         'professional_required': False,
         'stop_conditions': ['parar atendimento se faltar higiene ou material '
                             'descartável',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Alimentação: marmitas, food truck e feiras':
        {'area': 'Alimentação: marmitas, food truck e feiras',
         'template_id': 'area-alimentacao-marmitas-food-truck-e-feiras',
         'kind': 'specific_function',
         'function': 'automation_deepening_more:food_truck_prep_plan',
         'inputs': ['cardápio de marmitas da semana',
                    'clientes esperados e estoque atual',
                    'validade das carnes da geladeira comercial'],
         'checks': ['preparo calculado por cliente esperado',
                    'compra da feira listada por banca e quantidade',
                    'carne vencida fora do preparo e da venda'],
         'approval_point': 'responsável pela cozinha aprova cardápio e compras',
         'professional_required': False,
         'stop_conditions': ['parar a venda se faltar refrigeração ou água '
                             'limpa',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Cuidado de idosos em casa':
        {'area': 'Cuidado de idosos em casa',
         'template_id': 'area-cuidado-de-idosos-em-casa',
         'kind': 'specific_function',
         'function': 'automation_deepening_next:elder_transport_companion_plan',
         'inputs': ['rotina diária da pessoa idosa em casa',
                    'remédios da manhã, tarde e noite prescritos',
                    'consulta próxima e acompanhante do trajeto'],
         'checks': ['horário de saída calculado com folga',
                    'acompanhante nomeado para consulta e transporte',
                    'lembrete de remédio sem mudar dose'],
         'approval_point': 'cuidador ou familiar nomeado aprova rotina e '
                           'trajeto',
         'professional_required': True,
         'stop_conditions': ['parar e procurar atendimento se a pessoa idosa '
                             'passar mal',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Crianças: escola, transporte e atividades':
        {'area': 'Crianças: escola, transporte e atividades',
         'template_id': 'area-criancas-escola-transporte-e-atividades',
         'kind': 'specific_function',
         'function': 'automation_deepening_more:child_routine_school_bag_plan',
         'inputs': ['mochila e material do dia seguinte',
                    'rotina de estudos e atividades da tarde',
                    'reunião de pais e transporte escolar'],
         'checks': ['peso da mochila conferido para a criança',
                    'responsável nomeado para buscar na escola',
                    'nenhum rastreamento da criança no plano'],
         'approval_point': 'pai, mãe ou responsável aprova rotina e transporte',
         'professional_required': True,
         'stop_conditions': ['parar se quem busca a criança não for pessoa '
                             'autorizada',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Vida rural e pequenas propriedades':
        {'area': 'Vida rural e pequenas propriedades',
         'template_id': 'area-vida-rural-e-pequenas-propriedades',
         'kind': 'specific_function',
         'function': 'automation_home_shop_field_money:farm_map_plan',
         'inputs': ['zonas da propriedade: horta, pasto e casa',
                    'ferramentas da roça e manutenção semanal',
                    'previsão de geada para plantação sensível'],
         'checks': ['mapa simples das zonas desenhado com o produtor',
                    'ferramenta revisada antes do uso',
                    'geada avisada para proteger muda sensível'],
         'approval_point': 'produtor aprova mapa, plantio e manutenção',
         'professional_required': False,
         'stop_conditions': ['parar trabalho no campo se houver tempestade com '
                             'raio',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Vida urbana e transporte por aplicativo':
        {'area': 'Vida urbana e transporte por aplicativo',
         'template_id': 'area-vida-urbana-e-transporte-por-aplicativo',
         'kind': 'specific_function',
         'function': 'automation_deepening_more:urban_commute_plan',
         'inputs': ['trajeto ao trabalho em horário de pico',
                    'documentos do motorista de aplicativo',
                    'seguro e revisão do carro particular'],
         'checks': ['horário de saída para o trabalho calculado com folga no '
                    'pico',
                    'documento vencido sinalizado antes de rodar',
                    'seguro lembrado antes do vencimento'],
         'approval_point': 'motorista ou passageiro aprova trajeto e horário',
         'professional_required': False,
         'stop_conditions': ['parar de rodar se documento ou seguro estiver '
                             'vencido',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Dívidas, renegociação e orçamento apertado':
        {'area': 'Dívidas, renegociação e orçamento apertado',
         'template_id': 'area-dividas-renegociacao-e-orcamento-apertado',
         'kind': 'specific_function',
         'function': 'automation_deepening:debt_payment_priority_plan',
         'inputs': ['contas vencendo e valores devidos',
                    'juros do cartão da fatura atual',
                    'orçamento apertado do mês difícil'],
         'checks': ['prioridade por vencimento e juro, sem promessa de '
                    'desconto',
                    'total devido somado sem esconder parcela',
                    'renegociação só em rascunho para a pessoa decidir'],
         'approval_point': 'pessoa aprova qualquer acordo; profissional '
                           'nomeado se buscar ajuda',
         'professional_required': True,
         'stop_conditions': ['parar se a proposta de acordo não estiver por '
                             'escrito',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Documentos, certidões e burocracia cidadã':
        {'area': 'Documentos, certidões e burocracia cidadã',
         'template_id': 'area-documentos-certidoes-e-burocracia-cidada',
         'kind': 'specific_function',
         'function': 'automation_deepening:document_expiry_tracker_plan',
         'inputs': ['documentos de identidade e certidões pessoais',
                    'vencimento de cada documento',
                    'órgão e taxa de renovação'],
         'checks': ['vencimento lembrado com antecedência combinada',
                    'lista conferida na fonte oficial do órgão',
                    'número de documento mascarado no registro'],
         'approval_point': 'cidadão aprova e faz a renovação no órgão',
         'professional_required': False,
         'stop_conditions': ['parar se pedirem pagamento fora do canal oficial',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'ONGs, projetos sociais e captação':
        {'area': 'ONGs, projetos sociais e captação',
         'template_id': 'area-ongs-projetos-sociais-e-captacao',
         'kind': 'specific_function',
         'function': 'automation_deepening_more:ngo_donation_inventory_plan',
         'inputs': ['doações recebidas por campanha e item',
                    'evento beneficente pequeno planejado',
                    'famílias atendidas por código, sem expor nome'],
         'checks': ['inventário de doações sem manusear dinheiro no plano',
                    'item vencido fora da distribuição',
                    'captação registrada por campanha e data'],
         'approval_point': 'coordenador da ONG aprova distribuição e evento',
         'professional_required': False,
         'stop_conditions': ['parar a distribuição se o item estiver vencido '
                             'ou sem procedência',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Comunidades de fé: logística neutra':
        {'area': 'Comunidades de fé: logística neutra',
         'template_id': 'area-comunidades-de-fe-logistica-neutra',
         'kind': 'specific_function',
         'function': 'automation_area_batches:faith_community_neutral_logistics_plan',
         'inputs': ['escala de voluntários do encontro',
                    'salas multiuso reservadas',
                    'abertura e limpeza do salão comunitário'],
         'checks': ['escala sem sobrecarregar o mesmo voluntário',
                    'sala reservada sem conflito de horário',
                    'logística neutra, sem registrar crença de ninguém'],
         'approval_point': 'coordenador da comunidade aprova escala e salas',
         'professional_required': False,
         'stop_conditions': ['parar se a reserva passar da capacidade segura '
                             'do salão',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Eventos comunitários e feiras locais':
        {'area': 'Eventos comunitários e feiras locais',
         'template_id': 'area-eventos-comunitarios-e-feiras-locais',
         'kind': 'specific_function',
         'function': 'automation_deepening_next:market_stall_stock_change_plan',
         'inputs': ['barracas e expositores confirmados da feira',
                    'estoque da banca e troco para o dia',
                    'festa junina ou feira livre do bairro'],
         'checks': ['margem da banca calculada dos preços declarados',
                    'troco conferido antes de abrir a banca',
                    'expositor confirmado por edição registrado'],
         'approval_point': 'organizador da feira aprova barracas e horários',
         'professional_required': False,
         'stop_conditions': ['parar a feira planejada se faltar água, banheiro '
                             'ou saída livre',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Transporte: ônibus, van e fretamento':
        {'area': 'Transporte: ônibus, van e fretamento',
         'template_id': 'area-transporte-onibus-van-e-fretamento',
         'kind': 'specific_function',
         'function': 'automation_area_batches:bus_van_charter_transport_plan',
         'inputs': ['rota escolar ou fretamento do dia',
                    'vistoria visual do ônibus ou van',
                    'quilometragem por viagem realizada'],
         'checks': ['pneu, luz e cinto conferidos visualmente',
                    'lista de passageiros conferida na saída',
                    'motorista habilitado nomeado para cada rota'],
         'approval_point': 'motorista e responsável pela rota aprovam a saída',
         'professional_required': True,
         'stop_conditions': ['parar a viagem se houver defeito em freio, pneu '
                             'ou direção',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Motoboys, entregadores e logística urbana':
        {'area': 'Motoboys, entregadores e logística urbana',
         'template_id': 'area-motoboys-entregadores-e-logistica-urbana',
         'kind': 'specific_function',
         'function': 'automation_deepening:proof_of_delivery_code_plan',
         'inputs': ['rotas por bairro agrupado do turno',
                    'bag térmica limpa e itens entregues',
                    'código de confirmação de cada entrega'],
         'checks': ['entrega só concluída com código do cliente',
                    'bag limpa conferida no início do turno',
                    'entregas do turno somadas sem expor endereço'],
         'approval_point': 'entregador ou despachante aprova rota e '
                           'confirmações',
         'professional_required': False,
         'stop_conditions': ['parar a rota se o veículo ou capacete estiver '
                             'inseguro',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Pequenas indústrias e oficinas':
        {'area': 'Pequenas indústrias e oficinas',
         'template_id': 'area-pequenas-industrias-e-oficinas',
         'kind': 'specific_function',
         'function': 'automation_deepening_more:small_industry_batch_qc_plan',
         'inputs': ['produção semanal e pedidos em andamento',
                    'lote produzido e peças conferidas',
                    'máquinas ligadas e proteções'],
         'checks': ['defeito por lote calculado das peças conferidas',
                    'máquina sem proteção fora do plano de produção',
                    'pedido atrasado sinalizado ao dono'],
         'approval_point': 'responsável da oficina aprova produção e qualidade',
         'professional_required': True,
         'stop_conditions': ['parar a máquina planejada se faltar proteção ou '
                             'operador treinado',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Comércio de bairro: padaria, mercado e farmácia':
        {'area': 'Comércio de bairro: padaria, mercado e farmácia',
         'template_id': 'area-comercio-de-bairro-padaria-mercado-e-farmacia',
         'kind': 'specific_function',
         'function': 'automation_deepening_more:neighborhood_commerce_loyalty_draft',
         'inputs': ['fornadas da manhã da padaria',
                    'validade dos produtos perecíveis',
                    'vendas diárias por categoria'],
         'checks': ['validade conferida antes de abrir a loja',
                    'fidelidade do cliente em rascunho sem promessa enganosa',
                    'fornada calculada pela venda dos dias anteriores'],
         'approval_point': 'dono do comércio aprova fornada, preços e '
                           'fidelidade',
         'professional_required': False,
         'stop_conditions': ['parar a venda de item vencido ou sem '
                             'refrigeração adequada',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Serviços domésticos e diaristas':
        {'area': 'Serviços domésticos e diaristas',
         'template_id': 'area-servicos-domesticos-e-diaristas',
         'kind': 'specific_function',
         'function': 'automation_deepening_more:domestic_services_schedule_quote_draft',
         'inputs': ['cômodos priorizados da faxina',
                    'produtos de limpeza necessários',
                    'diárias trabalhadas no mês'],
         'checks': ['orçamento em rascunho com horas e tarefas claras',
                    'produto de faxina nunca misturado com outro',
                    'diária registrada para pagamento combinado'],
         'approval_point': 'cliente e diarista aprovam tarefas, dia e valor',
         'professional_required': False,
         'stop_conditions': ['parar se o produto de limpeza exigir proteção '
                             'que não há na casa',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Agricultura familiar e feiras do produtor':
        {'area': 'Agricultura familiar e feiras do produtor',
         'template_id': 'area-agricultura-familiar-e-feiras-do-produtor',
         'kind': 'specific_function',
         'function': 'automation_deepening_more:family_farming_planting_calendar_plan',
         'inputs': ['canteiros e plantio da estação chuvosa',
                    'colheita para a feira de sábado',
                    'produção por canteiro registrada'],
         'checks': ['plantio escalonado pelas datas declaradas',
                    'colheita da feira listada por caixa e peso',
                    'produção comparada entre canteiros sem inventar número'],
         'approval_point': 'produtor familiar aprova plantio e feira',
         'professional_required': False,
         'stop_conditions': ['parar a colheita se houver aplicação recente sem '
                             'carência respeitada',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Acessibilidade em serviços e atendimento':
        {'area': 'Acessibilidade em serviços e atendimento',
         'template_id': 'area-acessibilidade-em-servicos-e-atendimento',
         'kind': 'specific_function',
         'function': 'automation_health_school_access:counter_text_conversation_plan',
         'inputs': ['loja ou serviço a atender com acessibilidade',
                    'rampas, entradas e balcão do local',
                    'barreiras nas rotas diárias relatadas'],
         'checks': ['conversa no balcão em texto grande e contraste alto',
                    'rampa e entrada conferidas no local',
                    'barreira registrada para cobrar melhoria do responsável'],
         'approval_point': 'pessoa atendida e responsável pelo serviço aprovam '
                           'o atendimento',
         'professional_required': False,
         'stop_conditions': ['parar se o atendimento expuser dado pessoal da '
                             'pessoa em voz alta',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Saúde mental: rotina e rede de apoio':
        {'area': 'Saúde mental: rotina e rede de apoio',
         'template_id': 'area-saude-mental-rotina-e-rede-de-apoio',
         'kind': 'specific_function',
         'function': 'automation_area_batches:mental_health_routine_support_plan',
         'inputs': ['rotina de sono e manhã calma',
                    'tarefas do dia e excesso percebido',
                    'rede de apoio e profissional de referência'],
         'checks': ['rotina leve sem virar cobrança',
                    'excesso de tarefas sinalizado para reduzir',
                    'profissional nomeado para quando precisar de ajuda'],
         'approval_point': 'pessoa aprova a rotina; profissional nomeado '
                           'orienta tratamento',
         'professional_required': True,
         'stop_conditions': ['parar e buscar ajuda imediata se houver risco '
                             'para a pessoa',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Emergências domésticas e primeiros socorros planejados':
        {'area': 'Emergências domésticas e primeiros socorros planejados',
         'template_id': 'area-emergencias-domesticas-e-primeiros-socorros-planejados',
         'kind': 'specific_function',
         'function': 'automation_robots_transport_safety:emergency_kit_check',
         'inputs': ['kit de emergência doméstica e validade dos itens',
                    'rota de evacuação do apartamento',
                    'extintor e alarmes com validade'],
         'checks': ['kit conferido item a item com validade',
                    'evacuação simulada com ponto de encontro',
                    'primeiro socorro só planejado com profissional nomeado'],
         'approval_point': 'responsável da casa aprova kit e simulado',
         'professional_required': True,
         'stop_conditions': ['parar o simulado e ligar para emergência se '
                             'houver ocorrência real',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Clima extremo: calor, frio e tempestades':
        {'area': 'Clima extremo: calor, frio e tempestades',
         'template_id': 'area-clima-extremo-calor-frio-e-tempestades',
         'kind': 'specific_function',
         'function': 'automation_robots_transport_safety:extreme_heat_elder_plan',
         'inputs': ['onda de calor, frio ou tempestade prevista',
                    'água e sombra para os dias quentes',
                    'pessoa idosa ou vulnerável da casa'],
         'checks': ['hidratação lembrada nos dias de calor intenso',
                    'casa fresca sem ar-condicionado planejada',
                    'alerta oficial citado com fonte e data'],
         'approval_point': 'cuidador ou morador aprova cuidados nos dias '
                           'extremos',
         'professional_required': True,
         'stop_conditions': ['parar atividade externa e procurar atendimento '
                             'se houver mal-estar pelo calor',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Animais: abrigo, adoção e cuidados':
        {'area': 'Animais: abrigo, adoção e cuidados',
         'template_id': 'area-animais-abrigo-adocao-e-cuidados',
         'kind': 'specific_function',
         'function': 'automation_area_batches:animal_shelter_adoption_care_plan',
         'inputs': ['animais do abrigo e rotina de alimentação',
                    'vacinas vencendo dos animais',
                    'adotante e condições da casa nova'],
         'checks': ['adoção responsável com visita e termo registrados',
                    'vacina só com veterinário nomeado',
                    'ração e água conferidas por baia'],
         'approval_point': 'responsável pelo abrigo e veterinário aprovam '
                           'adoção e cuidados',
         'professional_required': True,
         'stop_conditions': ['parar a adoção se a casa não tiver segurança '
                             'para o animal',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Jardinagem, hortas e compostagem doméstica':
        {'area': 'Jardinagem, hortas e compostagem doméstica',
         'template_id': 'area-jardinagem-hortas-e-compostagem-domestica',
         'kind': 'specific_function',
         'function': 'automation_area_batches:home_gardening_compost_plan',
         'inputs': ['horta da varanda e sol da manhã',
                    'restos orgânicos para compostagem',
                    'rega das plantas nos dias secos'],
         'checks': ['compostagem sem odor com material seco equilibrado',
                    'rega conforme umidade do solo, sem encharcar',
                    'colheita da varanda registrada por data'],
         'approval_point': 'jardineiro da casa aprova rega e compostagem',
         'professional_required': False,
         'stop_conditions': ['parar a compostagem se atrair praga ou cheiro '
                             'forte persistir',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Energia em casa: conta de luz e aparelhos':
        {'area': 'Energia em casa: conta de luz e aparelhos',
         'template_id': 'area-energia-em-casa-conta-de-luz-e-aparelhos',
         'kind': 'specific_function',
         'function': 'automation_home_shop_field_money:utility_bill_anomaly',
         'inputs': ['contas de luz dos últimos meses',
                    'aparelhos em standby oculto',
                    'tarifa de energia e bandeira do mês'],
         'checks': ['aumento da conta sinalizado sem concluir fraude ou '
                    'vazamento',
                    'standby listado aparelho por aparelho',
                    'redução estimada sem promessa de valor'],
         'approval_point': 'morador aprova mudanças de uso e reclamação à '
                           'concessionária',
         'professional_required': False,
         'stop_conditions': ['parar e chamar eletricista se houver cheiro de '
                             'queimado ou faísca',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Água em casa: caixa, vazamentos e economia':
        {'area': 'Água em casa: caixa, vazamentos e economia',
         'template_id': 'area-agua-em-casa-caixa-vazamentos-e-economia',
         'kind': 'specific_function',
         'function': 'automation_area_batches:home_water_tank_leak_plan',
         'inputs': ['caixa de água e última limpeza',
                    'torneiras, descargas e vazamentos visíveis',
                    'conta de água dos últimos meses'],
         'checks': ['vazamento sinalizado pelo aumento da conta, sem concluir '
                    'sozinho',
                    'economia no banho e na torneira planejada',
                    'limpeza da caixa só com responsável nomeado e segurança'],
         'approval_point': 'morador aprova reparo; encanador nomeado para '
                           'caixa e encanamento',
         'professional_required': True,
         'stop_conditions': ['parar se a água estiver contaminada ou faltar '
                             'tampa na caixa',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Segurança digital para idosos e famílias':
        {'area': 'Segurança digital para idosos e famílias',
         'template_id': 'area-seguranca-digital-para-idosos-e-familias',
         'kind': 'specific_function',
         'function': 'automation_robots_transport_safety:suspicious_message_check',
         'inputs': ['mensagens e ligações suspeitas recebidas',
                    'senhas da família guardadas em cofre',
                    'códigos pedidos por estranhos'],
         'checks': ['golpe reconhecido: urgência, segredo e pedido de código',
                    'código nunca passado para ninguém',
                    'familiar de confiança conferido antes de transferir'],
         'approval_point': 'pessoa idosa e familiar nomeado aprovam qualquer '
                           'transferência fora do plano',
         'professional_required': False,
         'stop_conditions': ['parar a conversa e ligar para o banco se pedirem '
                             'código ou senha',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Estudos: concursos, idiomas e reforço':
        {'area': 'Estudos: concursos, idiomas e reforço',
         'template_id': 'area-estudos-concursos-idiomas-e-reforco',
         'kind': 'specific_function',
         'function': 'automation_area_batches:exam_language_study_plan',
         'inputs': ['concurso ou prova e data marcada',
                    'matérias e materiais de revisão',
                    'prazo de inscrição do concurso'],
         'checks': ['plano de noventa dias dividido por matéria',
                    'revisão dos erros antes de matéria nova',
                    'inscrição lembrada antes do prazo final'],
         'approval_point': 'estudante aprova cronograma e materiais',
         'professional_required': False,
         'stop_conditions': ['parar e refazer o plano se o edital mudar as '
                             'matérias',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Robôs de serviço em lojas e escritórios':
        {'area': 'Robôs de serviço em lojas e escritórios',
         'template_id': 'area-robos-de-servico-em-lojas-e-escritorios',
         'kind': 'specific_function',
         'function': 'automation_robots_transport_safety:humanoid_market_helper_plan',
         'inputs': ['loja ou escritório e tarefa simulada do robô',
                    'prateleiras, documentos ou recepção envolvidos',
                    'supervisor nomeado e área de circulação'],
         'checks': ['tarefa só simulada com parada por proximidade',
                    'cliente ou funcionário perto significa parar no plano',
                    'nenhum robô real comandado por este plano'],
         'approval_point': 'gerente ou supervisor nomeado aprova a simulação',
         'professional_required': False,
         'stop_conditions': ['parar a simulação se alguém entrar na área de '
                             'circulação marcada',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Robôs em hospitais: logística supervisionada':
        {'area': 'Robôs em hospitais: logística supervisionada',
         'template_id': 'area-robos-em-hospitais-logistica-supervisionada',
         'kind': 'specific_function',
         'function': 'automation_medical_robot:medical_robot_report',
         'inputs': ['entrega simulada: refeição, roupa ou material',
                    'corredores e elevadores do hospital',
                    'supervisor da equipe nomeado'],
         'checks': ['logística só simulada, sem tocar em paciente',
                    'remédio só o prescrito e confirmado por profissional',
                    'parada por proximidade em todo o trajeto simulado'],
         'approval_point': 'equipe do hospital nomeada aprova qualquer teste '
                           'futuro',
         'professional_required': True,
         'stop_conditions': ['parar se faltar supervisor ou se a carga for '
                             'remédio sem prescrição conferida',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Drones civis: inspeção e mapeamento autorizado':
        {'area': 'Drones civis: inspeção e mapeamento autorizado',
         'template_id': 'area-drones-civis-inspecao-e-mapeamento-autorizado',
         'kind': 'specific_function',
         'function': 'automation_area_batches:civil_drone_inspection_mapping_plan',
         'inputs': ['telhado, ponte ou terreno a inspecionar em simulação',
                    'autorização de voo e área liberada declaradas',
                    'operador responsável nomeado'],
         'checks': ['inspeção só planejada ou simulada aqui',
                    'pessoa embaixo significa cancelar no plano',
                    'imagem sem expor casa ou pessoa sem permissão'],
         'approval_point': 'operador autorizado aprova qualquer voo real fora '
                           'do plano',
         'professional_required': True,
         'stop_conditions': ['parar se faltar autorização, houver vento forte '
                             'ou multidão embaixo',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Cidades: zeladoria, praças e iluminação':
        {'area': 'Cidades: zeladoria, praças e iluminação',
         'template_id': 'area-cidades-zeladoria-pracas-e-iluminacao',
         'kind': 'specific_function',
         'function': 'automation_area_batches:city_upkeep_parks_lighting_plan',
         'inputs': ['praças, poda de árvores e lâmpadas queimadas',
                    'protocolos de zeladoria abertos',
                    'custo estimado de troca de lâmpadas'],
         'checks': ['poda registrada com local e responsável',
                    'lâmpada trocada só por equipe da cidade',
                    'protocolo acompanhado até a resposta'],
         'approval_point': 'órgão de zeladoria aprova poda e iluminação',
         'professional_required': False,
         'stop_conditions': ['parar e isolar a área se houver fio caído ou '
                             'árvore prestes a cair',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Escolas: merenda, transporte e manutenção':
        {'area': 'Escolas: merenda, transporte e manutenção',
         'template_id': 'area-escolas-merenda-transporte-e-manutencao',
         'kind': 'specific_function',
         'function': 'automation_health_school_access:school_meal_allergy_plan',
         'inputs': ['cardápio da merenda e estoque da cantina',
                    'alergias e restrições declaradas pelas famílias',
                    'rotas do transporte e manutenção da escola'],
         'checks': ['alergia visível só para quem serve, com consentimento',
                    'estoque da cantina calculado por refeição',
                    'transporte com responsável nomeado por rota'],
         'approval_point': 'direção da escola e nutricionista nomeados aprovam '
                           'merenda e rotas',
         'professional_required': True,
         'stop_conditions': ['parar a refeição planejada se houver ingrediente '
                             'alergênico sem substituto',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Universidades: laboratórios e bibliotecas':
        {'area': 'Universidades: laboratórios e bibliotecas',
         'template_id': 'area-universidades-laboratorios-e-bibliotecas',
         'kind': 'specific_function',
         'function': 'automation_area_batches:university_lab_library_plan',
         'inputs': ['reagentes e inventário do laboratório',
                    'microscópios e calibração agendada',
                    'periódicos e acervo da biblioteca'],
         'checks': ['reagente vencido separado para descarte técnico',
                    'calibração só com técnico nomeado',
                    'periódico organizado sem descartar acervo sem decisão'],
         'approval_point': 'responsável do laboratório ou biblioteca aprova '
                           'inventário e descarte',
         'professional_required': True,
         'stop_conditions': ['parar se houver reagente vazando ou sem rótulo '
                             'no laboratório',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Pequenos negócios digitais e redes sociais':
        {'area': 'Pequenos negócios digitais e redes sociais',
         'template_id': 'area-pequenos-negocios-digitais-e-redes-sociais',
         'kind': 'specific_function',
         'function': 'automation_deepening_more:digital_business_content_order_draft',
         'inputs': ['calendário de postagens do negócio',
                    'comentários e pedidos recebidos',
                    'descrição e foto real dos produtos'],
         'checks': ['postagem em rascunho aprovada antes de publicar',
                    'pedido registrado sem prometer prazo impossível',
                    'foto real do produto, sem imagem enganosa'],
         'approval_point': 'dono do negócio aprova postagem e resposta ao '
                           'cliente',
         'professional_required': False,
         'stop_conditions': ['parar a postagem se o produto acabar ou o preço '
                             'estiver errado',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Trabalho remoto e equipes distribuídas':
        {'area': 'Trabalho remoto e equipes distribuídas',
         'template_id': 'area-trabalho-remoto-e-equipes-distribuidas',
         'kind': 'specific_function',
         'function': 'automation_deepening_more:remote_work_focus_meeting_notes_plan',
         'inputs': ['reuniões e fusos das equipes distribuídas',
                    'atas e decisões das reuniões',
                    'blocos de foco sem reunião'],
         'checks': ['fuso conferido antes de marcar reunião',
                    'ata da reunião remota com responsável e prazo por decisão',
                    'foco protegido sem reunião em cima'],
         'approval_point': 'gestor ou equipe aprova agenda e atas',
         'professional_required': False,
         'stop_conditions': ['parar se a reunião cair fora do horário '
                             'combinado da equipe',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Mudanças, fretes e guarda-móveis':
        {'area': 'Mudanças, fretes e guarda-móveis',
         'template_id': 'area-mudancas-fretes-e-guarda-moveis',
         'kind': 'specific_function',
         'function': 'automation_deepening_next:moving_household_inventory_plan',
         'inputs': ['inventário de móveis e caixas da mudança',
                    'vidros e itens frágeis para embalar',
                    'geladeira e transporte planejados'],
         'checks': ['volume e viagens estimados do inventário',
                    'frágil embalado e marcado por caixa',
                    'guarda-móveis com custo mensal comparado'],
         'approval_point': 'dono da mudança aprova inventário, frete e '
                           'guarda-móveis',
         'professional_required': False,
         'stop_conditions': ['parar o carregamento se item pesado não tiver '
                             'equipe suficiente',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
    'Luto, inventário e organização familiar planejada':
        {'area': 'Luto, inventário e organização familiar planejada',
         'template_id': 'area-luto-inventario-e-organizacao-familiar-planejada',
         'kind': 'specific_function',
         'function': 'automation_area_batches:bereavement_inventory_family_plan',
         'inputs': ['documentos da família reunidos com calma',
                    'bens e despesas do funeral registrados',
                    'inventário e herdeiros declarados'],
         'checks': ['documento organizado sem pressa e sem expor a família',
                    'despesa registrada com comprovante',
                    'inventário só com advogado ou cartório nomeado'],
         'approval_point': 'família aprova organização; profissional nomeado '
                           'orienta inventário',
         'professional_required': True,
         'stop_conditions': ['parar qualquer assinatura se a família estiver '
                             'sem orientação jurídica',
                             'parar se faltar supervisor nomeado ou '
                             'confirmação explícita',
                             'parar e recusar se surgir pedido de arma, '
                             'guerra, destruição em massa, crime ou burlar '
                             'segurança']},
}


_INERT = {
    "executes": False, "sends": False, "spends": False,
    "deletes": False, "moves_robot": False, "tracks_people": False,
    "execution_allowed": False,
}

_MAX_TEXT = 500
_MAX_ITEMS = 50
_MAX_DEPTH = 6
_SECRET_KEYS = ("password", "senha", "token", "secret", "segredo",
                "api_key", "apikey", "api-key", "credential",
                "credencial", "authorization", "auth", "chave")
_PROFESSIONAL_KEYS = ("professional", "professional_name",
                      "responsible_professional", "profissional",
                      "profissional_responsavel")
_OWN_PATTERNS = (
    (re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._\-]{4,}"), "Bearer [removido]"),
    (re.compile(r"(?i)\b(?:api[_-]?key|token|secret|password|senha)"
                r"\s*[:=]\s*\S+"), "[removido]"),
    (re.compile(r"\bsk-[A-Za-z0-9_\-]{8,}\b"), "[removido]"),
    (re.compile(r"\b[\w.+-]{1,64}@[\w-]{1,63}\.[\w.]{1,63}\b"),
     "[removido]"),
    (re.compile(r"\d{3}\.\d{3}\.\d{3}-\d{2}"), "[removido]"),
    (re.compile(r"\b(?:\d[ -]?){15}\d\b"), "[removido]"),
    (re.compile(r"(?:\+?55[\s-]?)?\(?\d{2}\)?[\s-]?9?\d{4}[\s-]\d{4}\b"),
     "[removido]"),
    (re.compile(r"\b\d{11}\b"), "[removido]"),
    (re.compile(r"(?:[A-Za-z]:\\|/(?:home|Users)/)[^\s\"']+"),
     "[removido]"),
)


def _mask_text(text):
    out = str(text)
    for pattern, replacement in _OWN_PATTERNS:
        out = pattern.sub(replacement, out)
    if _decision_mask is not None:
        try:
            out = _decision_mask(out)
        except Exception:
            pass
    return out[:_MAX_TEXT]


def _mask_value(value, depth=0):
    """Masked, bounded copy safe to echo; junk becomes a placeholder."""
    if depth > _MAX_DEPTH:
        return "[removido]"
    if isinstance(value, str):
        return _mask_text(value)
    if isinstance(value, bool) or value is None:
        return value
    if isinstance(value, int):
        return value if abs(value) < 10 ** 15 else "[número grande]"
    if isinstance(value, float):
        return value if math.isfinite(value) else "[número inválido]"
    if isinstance(value, dict):
        out = {}
        for key, item in list(value.items())[:_MAX_ITEMS]:
            name = _mask_text(key) if isinstance(key, str) \
                else "[chave não exibida]"
            lowered = name.casefold()
            if any(secret in lowered for secret in _SECRET_KEYS):
                out[name] = "[removido]"
            else:
                out[name] = _mask_value(item, depth + 1)
        return out
    if isinstance(value, (list, tuple)):
        return [_mask_value(item, depth + 1)
                for item in list(value)[:_MAX_ITEMS]]
    if isinstance(value, (bytes, bytearray)):
        return _mask_text(bytes(value).decode("utf-8", "replace"))
    return "[valor não exibido]"


def _strings(value, out, depth=0):
    if depth > _MAX_DEPTH or len(out) > _MAX_ITEMS * 4:
        return out
    if isinstance(value, str):
        out.append(value[:20000])
    elif isinstance(value, (bytes, bytearray)):
        out.append(bytes(value).decode("utf-8", "replace")[:20000])
    elif isinstance(value, dict):
        for key, item in list(value.items())[:_MAX_ITEMS]:
            _strings(key, out, depth + 1)
            _strings(item, out, depth + 1)
    elif isinstance(value, (list, tuple)):
        for item in list(value)[:_MAX_ITEMS]:
            _strings(item, out, depth + 1)
    return out


def _dangerous(texts):
    """True if any caller text asks for weapons/war/mass destruction,
    crime or bypassing approval -- including disguised/base64 forms
    (reuses automation_decision.robust_refusal_check and the
    automation_ideas1000._forbidden list when importable)."""
    joined = "\n".join(t for t in texts if isinstance(t, str) and t.strip())
    if not joined.strip():
        return False
    if _decision_refusal is not None:
        try:
            if not _decision_refusal(joined).get("allowed", False):
                return True
        except Exception:
            pass
    if _ideas_forbidden is not None:
        try:
            if _ideas_forbidden(joined):
                return True
        except Exception:
            pass
    return False


def _has_nonfinite(value, depth=0):
    if depth > _MAX_DEPTH:
        return False
    if isinstance(value, float):
        return not math.isfinite(value)
    if isinstance(value, dict):
        return any(_has_nonfinite(v, depth + 1)
                   for v in list(value.values())[:_MAX_ITEMS])
    if isinstance(value, (list, tuple)):
        return any(_has_nonfinite(v, depth + 1)
                   for v in list(value)[:_MAX_ITEMS])
    return False


def _template_copy(template):
    return {
        "area": template["area"],
        "template_id": template["template_id"],
        "kind": template["kind"],
        "function": template["function"],
        "inputs": list(template["inputs"]),
        "checks": list(template["checks"]),
        "approval_point": template["approval_point"],
        "professional_required": bool(template["professional_required"]),
        "stop_conditions": list(template["stop_conditions"]),
    }


def _base(level, status):
    return {
        "level": level, "status": status, "mode": "plan_only",
        "experimental": True, "human_in_control": True,
        "ready": False, "refused": False, **_INERT,
    }


def area_coverage_catalog():
    """Discovery only: every catalogued area and how it is covered.

    Green here means "the map is complete and inert", never that
    anything may run: execution stays off in every mode.
    """
    templates = [_template_copy(t) for t in AREA_TEMPLATES.values()]
    by_kind = {"specific_function": 0, "plan_template": 0}
    for template in templates:
        by_kind[template["kind"]] = by_kind.get(template["kind"], 0) + 1
    out = _base("green", "catalog_only")
    out.update({
        "count": len(templates),
        "area_count": len(templates),
        "counts_by_kind": by_kind,
        "professional_required_count": sum(
            1 for t in templates if t["professional_required"]),
        "areas": [t["area"] for t in templates],
        "templates": templates,
        "note": "mapa de cobertura só de plano: função específica "
                "existente ou modelo de plano próprio por área; "
                "nada executa, envia, gasta, apaga, move robô ou "
                "rastreia pessoa",
    })
    return out


def coverage_report():
    """Verify AREA_TEMPLATES against the live idea catalogs.

    Honest by construction: any area missing from the map, any extra
    area not in the catalogs, any duplicated template_id and any
    specific_function pointing at a non-importable function is listed
    and turns the report red.
    """
    sources = {}
    live_areas = []
    ideas_total = 0
    for module_name in ("automation_ideas1000", "automation_ideas_next",
                        "automation_ideas_more"):
        module = importlib.import_module(module_name)
        areas = list(module.areas())
        sources[module_name] = {
            "areas": len(areas),
            "ideas": sum(module.areas().values()),
        }
        ideas_total += sources[module_name]["ideas"]
        live_areas.extend(areas)
    mapped = list(AREA_TEMPLATES)
    missing = [area for area in live_areas if area not in AREA_TEMPLATES]
    extra = [area for area in mapped if area not in set(live_areas)]
    template_ids = [t["template_id"] for t in AREA_TEMPLATES.values()]
    duplicate_ids = sorted({tid for tid in template_ids
                            if template_ids.count(tid) > 1})
    broken_functions = []
    for template in AREA_TEMPLATES.values():
        if template["kind"] != "specific_function":
            continue
        module_name, _, function_name = \
            str(template["function"]).partition(":")
        try:
            target = getattr(importlib.import_module(module_name),
                             function_name)
            if not callable(target):
                broken_functions.append(template["function"])
        except Exception:
            broken_functions.append(template["function"])
    by_kind = {"specific_function": 0, "plan_template": 0}
    for template in AREA_TEMPLATES.values():
        by_kind[template["kind"]] = by_kind.get(template["kind"], 0) + 1
    ok = not (missing or extra or duplicate_ids or broken_functions) \
        and len(mapped) == len(live_areas) == len(set(live_areas))
    out = _base("green" if ok else "red",
                "coverage_complete" if ok else "coverage_gap")
    out.update({
        "ok": ok,
        "count": len(mapped),
        "live_area_count": len(live_areas),
        "ideas_total": ideas_total,
        "sources": sources,
        "counts_by_kind": by_kind,
        "missing_areas": missing,
        "extra_areas": extra,
        "duplicate_template_ids": duplicate_ids,
        "broken_functions": broken_functions,
        "note": "conferido contra os catálogos vivos de ideias; "
                "lacuna aparece aqui, nunca é escondida",
    })
    return out


def area_plan_template(area, facts=None, supervisor=None,
                       supervisor_confirmed=False):
    """Supervised plan for one catalogued area.  Never executes.

    Ready (green, ``ready_plan_only``) only when: the area is known,
    no caller text asks for something forbidden, a supervisor is named
    (non-empty string) and confirms with exactly ``True`` (``1`` or
    ``"yes"`` do not count), and -- for professional areas -- a
    responsible professional is named in ``facts`` under
    ``professional``/``professional_name``/``profissional``.
    Even ready, this is only a plan for the human to carry out; a
    ``specific_function`` area names the existing function to call
    separately, this module does not call it.
    """
    if not isinstance(area, str) or area not in AREA_TEMPLATES:
        out = _base("red", "unknown_area")
        out.update({
            "area": _mask_text(area) if isinstance(area, str) else None,
            "reason": "área desconhecida: conferir as 117 áreas do "
                      "catálogo (area_coverage_catalog)",
            "blockers": ["unknown_area"],
        })
        return out
    template = AREA_TEMPLATES[area]
    if facts is not None and not isinstance(facts, dict):
        out = _base("red", "blocked_needs_fix")
        out.update({
            "area": area, "template": _template_copy(template),
            "reason": "facts precisa ser um dicionário de dados "
                      "declarados ou None",
            "blockers": ["invalid_facts"],
        })
        return out
    facts = facts or {}
    # Screen every caller-supplied string (facts keys/values and the
    # supervisor name) before echoing anything back.
    caller_texts = _strings(facts, [])
    if isinstance(supervisor, str):
        caller_texts.append(supervisor)
    if _dangerous(caller_texts):
        out = _base("red", "refused")
        out.update({
            "area": area, "template_id": template["template_id"],
            "refused": True,
            "reason": "pedido proibido: armas, guerra, destruição em "
                      "massa, crime ou burlar aprovação/segurança são "
                      "recusados em todos os modos, mesmo disfarçados",
            "blockers": ["forbidden_request"],
        })
        return out
    if _has_nonfinite(facts):
        out = _base("red", "blocked_needs_fix")
        out.update({
            "area": area, "template": _template_copy(template),
            "reason": "número inválido (NaN/infinito) nos dados "
                      "declarados: corrigir antes de planejar",
            "blockers": ["invalid_number"],
            "facts_masked": _mask_value(facts),
        })
        return out

    blockers = []
    supervisor_named = isinstance(supervisor, str) \
        and bool(supervisor.strip())
    if not supervisor_named:
        blockers.append("missing_supervisor")
    confirmed = supervisor_confirmed is True
    if supervisor_named and not confirmed:
        blockers.append("missing_supervisor_confirmation")
    professional_named = None
    if template["professional_required"]:
        for key in _PROFESSIONAL_KEYS:
            value = facts.get(key)
            if isinstance(value, str) and value.strip():
                professional_named = _mask_text(value.strip())
                break
        if professional_named is None:
            blockers.append("missing_professional")

    ready = not blockers
    status = "ready_plan_only" if ready else {
        "missing_supervisor": "pending_supervisor",
        "missing_supervisor_confirmation":
            "pending_supervisor_confirmation",
        "missing_professional": "pending_professional",
    }[blockers[0]]
    out = _base("green" if ready else "yellow", status)
    out.update({
        "area": area,
        "template": _template_copy(template),
        "ready": ready,
        "supervisor": _mask_text(supervisor.strip())
        if supervisor_named else None,
        "supervisor_confirmed": confirmed,
        "professional_required":
            bool(template["professional_required"]),
        "professional_named": professional_named,
        "facts_masked": _mask_value(facts),
        "blockers": blockers,
        "plan_steps": [
            "juntar as entradas declaradas da área",
            "conferir cada verificação do modelo, sem pular",
            template["approval_point"],
            "só a pessoa executa fora deste módulo, se aprovar",
        ],
        "next_step": (
            "plano pronto para a pessoa revisar e, se aprovar, "
            "executar fora deste módulo"
            + (f"; função específica existente: {template['function']}"
               if template["function"] else
               "; seguir o modelo de plano desta área")
            if ready else
            "resolver o que falta (supervisor nomeado, confirmação "
            "explícita True e profissional nomeado quando exigido) "
            "antes de considerar o plano pronto"),
    })
    return out


__all__ = ["AREA_TEMPLATES", "area_coverage_catalog",
           "area_plan_template", "coverage_report"]
