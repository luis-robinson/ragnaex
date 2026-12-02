class_name StartCatalog
extends RefCounted
## Começos rápidos da criação de personagem (MVP: testar cada faixa sem jogar a anterior).
## `quest` = quest que começa ATIVA; toda a cadeia de pré-requisitos dela vem concluída (sem as recompensas), e também
## toda quest não repetível abaixo do nível do começo (laterais do Vale, Catacumbas): o diário começa limpo na faixa nova.
## `gear_tier` = equipamento comum desse tier vestido (armas da 1ª build da classe), como um bot do nível.
## Moedas Lendárias: Balance.START_PRESET_COINS em todo começo rápido (comprar o conjunto lendário na Relicária).
## `party` = bots do mesmo nível já no grupo, com o jogador de líder: [classe, build].
## `map`/`at` = onde começa (sem isso, Aldara); `welcome` = aviso ao entrar.

const PRESETS := {
	1: {"label": "Nível 1", "hint": "O começo normal, em Aldara."},
	10: {"label": "Nível 10", "hint": "Teste: nível 10, equipamento de Ferro, Moedas Lendárias de sobra para o conjunto lendário, a quest para a Floresta e um grupo pronto (caçadora, elementalista, druida e paladino).",
		"level": 10, "gold": 1500, "gear_tier": 1, "quest": "q08_forest",
		"items": {"legend_coin": Balance.START_PRESET_COINS, "potion_hp_m": 10, "potion_mp_m": 10},
		"party": [["ranger", "cacador"], ["elementalist", "fogo"], ["druid", "xama"], ["paladin", "guardiao"]],
		"welcome": "Começo rápido (nível 10): a Capitã Mira manda você à Floresta. Portão leste do vale, depois o Ranger Teo."},
	16: {"label": "Nível 16", "hint": "Teste da Cidade Élfica: nível 16, equipamento de Mitril, Moedas Lendárias de sobra, grupo pronto, no Posto dos Caçadores com a garganta élfica aberta.",
		"level": 16, "gold": 4000, "gear_tier": 2, "quest": "el3_scout", "map": "field_forest", "at": [-5.0, -12.0],
		"items": {"legend_coin": Balance.START_PRESET_COINS, "potion_hp_m": 15, "potion_mp_m": 15, "elixir_might": 3},
		"party": [["ranger", "cacador"], ["elementalist", "fogo"], ["druid", "xama"], ["paladin", "guardiao"]],
		"welcome": "Começo rápido (nível 16): Posto dos Caçadores. Saia pelo portão norte, passe a Árvore-Mãe e a garganta élfica: a Batedora Yara espera no cerco."},
	20: {"label": "Nível 20", "hint": "Teste do terceiro andar (Luz contra Trevas): nível 20, Rei Élfico derrotado, equipamento de Mitril, Moedas Lendárias de sobra, Prata Consagrada e Fragmentos da Aurora para aprimorar, grupo completo, na praça da catedral do Bastião da Aurora.",
		"level": 20, "gold": 8000, "gear_tier": 2, "quest": "q12_ruins", "map": "field_ruins", "at": [-17.0, 12.0],
		"items": {"legend_coin": Balance.START_PRESET_COINS, "potion_hp_m": 25, "potion_mp_m": 25, "elixir_might": 5, "elf_steel": 10, "mother_sap": 2, "holy_silver": 10, "dawn_shard": 3},
		"party": [["paladin", "guardiao"], ["bishop", "sacerdote"], ["ranger", "cacador"], ["elementalist", "fogo"]],
		"welcome": "Começo rápido (nível 20): Bastião da Aurora, praça da catedral. Fale com o Marechal Aldric (ao lado) para começar: segurar os portões, depois as três fortalezas."},
	30: {"label": "Nível 30", "hint": "Teste do Ato II: nível 30, Ato I concluído, Moedas Lendárias de sobra, grupo completo (paladino, bispo, caçadora e elementalista), em Porto Esperança com o cerco começando.",
		"level": 30, "gold": 20000, "gear_tier": 4, "quest": "hx_first_wave", "map": "city_port",
		"items": {"legend_coin": Balance.START_PRESET_COINS, "potion_hp_m": 30, "potion_mp_m": 30, "elixir_might": 5},
		"party": [["paladin", "guardiao"], ["bishop", "sacerdote"], ["ranger", "cacador"], ["elementalist", "fogo"]],
		"welcome": "Começo rápido (nível 30): Porto Esperança. O Governador pede ajuda contra os ginetes no portão; a paliçada ainda tem três vãos abertos."},
	# Ato III (GDD ato3-excesso-45-50 §8; D2 = chegada direto em Lumeria): começa em Lumeria, no Bairro dos Lúcidos, diante do
	# cristal (MapsCatalog.CRYSTALS). A 1ª missão do Ato III (`hx3_arrival`, REACH Lumeria) já vem ativa e se cumpre ao chegar.
	45: {"label": "Nível 45", "hint": "Teste do Ato III: nível 45, Ato II concluído, ascensão feita, teias gastas, Moedas Lendárias de sobra para o conjunto 45, grupo completo (paladino, bispo, berserker e elementalista), em Lumeria.",
		"level": 45, "gold": 20000, "gear_tier": 5, "done": ["hx_act2_epilogue"], "quest": "hx3_arrival", "spend_web": true, "map": "city_lumeria", "at": [-72.9, -4.3],
		"items": {"legend_coin": Balance.START_PRESET_COINS, "potion_hp_m": 30, "potion_mp_m": 30, "elixir_might": 5},
		"party": [["paladin", "guardiao"], ["bishop", "sacerdote"], ["berserker", "executor"], ["elementalist", "fogo"]],
		"welcome": "Começo rápido (nível 45): Lumeria, Bairro dos Lúcidos, ao lado do cristal. A Irmã Clara está na praça; a festa lá fora não para."},
	# Ato IV (GDD ato4-enxame-50-55 §8.1): Ato III concluído, ascensão feita, teias gastas, moedas para o conjunto 50.
	# Começa no Forte Semeadura (city_semeadura, WP5), na praça, ao lado do cristal (MapsCatalog.CRYSTALS).
	50: {"label": "Nível 50", "hint": "Teste do Ato IV: nível 50, Ato III concluído, ascensão feita, teias gastas, Moedas Lendárias de sobra para o conjunto 50, grupo completo (paladino, bispo, berserker e elementalista). Começa no Forte Semeadura, ao lado do cristal; a Trincheira do sul está sob investida.",
		"level": 50, "gold": 30000, "gear_tier": 6, "done": ["hx3_epilogue"], "quest": "hx4_arrival", "spend_web": true, "map": "city_semeadura", "at": [2.2, 9.6],
		"items": {"legend_coin": Balance.START_PRESET_COINS, "potion_hp_m": 30, "potion_mp_m": 30, "elixir_might": 5},
		"party": [["paladin", "guardiao"], ["bishop", "sacerdote"], ["berserker", "executor"], ["elementalist", "fogo"]],
		"welcome": "Começo rápido (nível 50): Forte Semeadura, ao lado do cristal. O Comandante Brena está na praça; ao sul, a Ninhada sobe contra a Trincheira de Fogo."},
	# Ato V (GDD ato5-tributo-55-60 §8.1): Ato IV concluído, ascensão feita, teias gastas, equipamento tier 54, moedas para o conjunto 55.
	# Começa no Acampamento da Concórdia (city_concordia, WP5), na praça, ao lado do cristal (MapsCatalog.CRYSTALS).
	55: {"label": "Nível 55", "hint": "Teste do Ato V: nível 55, Ato IV concluído, ascensão feita, teias gastas, Moedas Lendárias de sobra para o conjunto 55, grupo completo (paladino, bispo, berserker e elementalista). Começa no Acampamento da Concórdia, ao lado do cristal; a Linha de Estacas ao norte está sob investida.",
		"level": 55, "gold": 40000, "gear_tier": 7, "done": ["hx4_epilogue"], "spend_web": true, "map": "city_concordia", "at": [1.4, 9.8],
		"items": {"legend_coin": Balance.START_PRESET_COINS, "potion_hp_m": 30, "potion_mp_m": 30, "elixir_might": 5},
		"party": [["paladin", "guardiao"], ["bishop", "sacerdote"], ["berserker", "executor"], ["elementalist", "fogo"]],
		"welcome": "Começo rápido (nível 55): Acampamento da Concórdia, ao lado do cristal. A Marechala Vitória está na praça; ao norte, os Votivos marcham contra a Linha de Estacas."},
}
