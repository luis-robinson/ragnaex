"""Banco de música do RagnaEx: faixas CC0 do OpenGameArt (licença conferida na página de cada uma em 2026-11-10: só "CC0",
nenhuma com licença dupla; as do Ato II — porto, costa, goblins — em 2026-11-11; horda, kharzun e kharzun_citadel em 2026-11-12; as do Ato III em 2026-11-23; as do Ato IV em 2026-12-02; as do Ato V em 2026-12-03). Baixa para .godot/music_cache, copia para assets/audio/music/<tema>.<ext> e escreve
assets/audio/music/CREDITS.md. Os temas são os de game/audio/music.gd (Music.MAP_THEME, "chefe", "investida").

    python tools/audio/build_music.py        (depois: godot --headless --path . --import)
"""
import os
import shutil
import urllib.parse
import urllib.request
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CACHE = os.path.join(ROOT, ".godot", "music_cache")
OUT = os.path.join(ROOT, "assets", "audio", "music")
FILES = "https://opengameart.org/sites/default/files/"

# tema -> (arquivo no OpenGameArt, dentro do zip ou "", título, autor, página)
TRACKS = {
    "aldara": ("TownTheme.mp3", "", "Town Theme RPG", "cynicmusic", "town-theme-rpg"),
    "taverna": ("The_Old_Tower_Inn.mp3", "", "Medieval: The Old Tower Inn", "RandomMind", "medieval-the-old-tower-inn"),
    "campo": ("the_field_of_dreams.mp3", "", "The Field Of Dreams", "pauliuw", "the-field-of-dreams"),
    "elfos": ("forest_2_0.ogg", "", "Cathedral in the forest (ambient loop)", "congusbongus", "cathedral-in-the-forest-ambient-loop"),
    "bastiao": ("A%20Legend%20Will%20Rise.mp3", "", "A Legend Will Rise (Orchestral)", "CodeManu", "a-legend-will-rise-orchestral"),
    "masmorra": ("dungeon002_0.ogg", "", "Dungeon Ambience", "yd", "dungeon-ambience"),
    "caverna": ("dark_cavern_ambient_001.ogg", "", "Dark Cavern Ambient", "Paul Wortmann", "dark-cavern-ambient"),
    "catacumbas": ("JRPG%20Music%20Pack%20%233%20%5BEvil%5D%20by%20Juhani%20Junkala.zip", "Evil2 - Catacombs.ogg", "Catacombs (JRPG Pack 3 Evil)", "Juhani Junkala (SubspaceAudio)", "jrpg-pack-3-evil"),
    "trevas": ("JRPG%20Music%20Pack%20%233%20%5BEvil%5D%20by%20Juhani%20Junkala.zip", "Evil1 - Ancient Evil Awakens.ogg", "Ancient Evil Awakens (JRPG Pack 3 Evil)", "Juhani Junkala (SubspaceAudio)", "jrpg-pack-3-evil"),
    "cidadela": ("JRPG%20Music%20Pack%20%233%20%5BEvil%5D%20by%20Juhani%20Junkala.zip", "Evil3 - Apocalypse.ogg", "Apocalypse (JRPG Pack 3 Evil)", "Juhani Junkala (SubspaceAudio)", "jrpg-pack-3-evil"),
    "chefe": ("bosstheme_WO_low_0.mp3", "", "Boss Fight", "Lisboa", "boss-fight-0"),
    "investida": ("battleThemeA.mp3", "", "Battle Theme A", "cynicmusic", "battle-theme-a"),
    # Ato II (A Horda)
    "porto": ("port_town_in_game.ogg", "", "Port Town Loop", "beardalaxy", "port-town-loop"),
    "costa": ("song_of_the_sea_0.ogg", "", "Song of the Sea", "Kistol", "song-of-the-sea"),
    "goblins": ("Krakatoa_0.ogg", "", "Krakatoa", "Kistol", "krakatoa"),
    # Ato II (fase 2): acampamentos da Horda e Estepes (CC0 conferida 2026-11-12)
    "horda": ("orcs_victorious_2024.ogg", "", "Orcs Victorious (2024)", "Bobjt", "orcs-victorious"),
    # Ato II (fase 3): Monte Kharzun e Salão dos Matadores (tambores e tímpanos de guerra) e a Cidadela (coro grave); CC0 conferida 2026-11-12
    "kharzun": ("war%20theme_0.ogg", "", "War Theme", "Spring Spring", "war-theme"),
    "kharzun_citadel": ("Fantasy%20Choir%202.mp3", "", "Fantasy Choir 2 (Fantasy Choir: 3 Orchestral Pieces)", "cesisco", "fantasy-choir-3-orchestral-pieces"),
    # Ato III parte 1 (O Excesso, WP12): CC0 conferida na página de cada faixa em 2026-11-23 (só "CC0", nenhuma dupla)
    "lumeria": ("4_music_box_tracks_ogg.zip", "musicbox1_spooky_waltz.ogg", "Spooky Waltz (4 Music Box Tracks)", "Aureolus_Omicron", "4-music-box-tracks"),
    "lumeria_morning": ("morning_2d.2_0.ogg", "", "Morning Sky", "Centurion_of_war", "morning-sky"),
    "perfume": ("slowerstringsmelody_1.ogg", "", "Slow Strings Melody", "Tozan", "slower-strings-melody"),
    "parade": ("childrens_march_theme.zip", "Children's March Theme.ogg", "Children's March Theme", "CleytonKauffman", "childrens-march-theme"),
    "rift": ("Heavenly%20Loop_0.ogg", "", "Heavenly Loop", "isaiah658", "heavenly-loop"),
    "rift_raid": ("kokopellis_graveyard_theme.zip", "Kokopelli's Graveyard.ogg", "Kokopelli's Graveyard Theme", "CleytonKauffman", "kokopellis-graveyard-theme"),
    "espelhos": ("apparitions_ball.ogg", "", "Apparitions Ball", "Bobjt", "apparitions-ball"),
    "adegas": ("death_waltz.ogg", "", "Death Waltz", "northivanastan", "death-waltz"),
    "coro": ("Fantasy%20Choir%203.mp3", "", "Fantasy Choir 3 (Fantasy Choir: 3 Orchestral Pieces)", "cesisco", "fantasy-choir-3-orchestral-pieces"),
    # Ato IV (O Enxame Vivo, WP12, GDD ato4 §10.1): CC0 conferida na página de cada faixa em 2026-12-02 (só "CC0", nenhuma dupla);
    # escolha pela descrição da página (revisão de ouvido pendente: GDD §10.6)
    "semeadura": ("GameMusic_ForestTheme_24_0.mp3", "", "Dark Forest Theme", "cynicmusic", "dark-forest-theme"),
    "semeadura_harvest": ("harvestseason_2.mp3", "", "Medieval: Harvest Season", "RandomMind", "medieval-harvest-season"),
    "living_fields": ("ruskerdax_-_the_creep.mp3", "", "The Creep", "Ruskerdax", "the-creep"),
    "spore_wood": ("biolumina_0.ogg", "", "Biolumina", "Tsorthan Grove", "biolumina"),
    "hive": ("evil_0.ogg", "", "A lurking evil (horror ambience)", "congusbongus", "a-lurking-evil-horror-ambience"),
    "hive_raid": ("JRPG%20Music%20Pack%20%233%20%5BEvil%5D%20by%20Juhani%20Junkala.zip", "Evil4 - Witch's Lair.ogg", "Witch's Lair (JRPG Pack 3 Evil)", "Juhani Junkala (SubspaceAudio)", "jrpg-pack-3-evil"),
    "choir_hunger": ("Juhani%20Junkala%20-%20Post%20Apocalyptic%20Wastelands%20%5BLoop%20Ready%5D.ogg", "", "Post Apocalyptic Wastelands (Horror Atmosphere)", "Juhani Junkala (SubspaceAudio)", "horror-atmosphere"),
    # Ato V (O Tributo, WP12, GDD ato5 §10.1): CC0 conferida na página de cada faixa em 2026-12-03 (só "CC0", nenhuma dupla);
    # escolha pela descrição da página (revisão de ouvido pendente). "votive_arena" = o tema "arena" do GDD (o nome "arena"
    # já é o Campo de Caça da Guilda, que reusa a investida)
    "concordia": ("march2_0.ogg", "", "Some militaristic tune", "Spring Spring", "some-militaristic-tune"),
    "concordia_calm": ("Lament_for_a_Warriors_Soul_REUPLOAD.mp3", "", "Fantasy: Lament for a Warrior's Soul", "RandomMind", "fantasy-lament-for-a-warriors-soul"),
    "ash": ("ruined_city_theme.zip", "Ruined City Theme.ogg", "Ruined City Theme", "CleytonKauffman", "ruined-city-theme"),
    "forge": ("KOHLE%20UND%20STAHL%20KEMISCHER%20KRIEGSPRODUKTION_0.ogg", "", "Kohle und Stahl Kemischer Kriegsproduktion", "Spring Spring", "kohle-und-stahl-kemischer-kriegsproduktion"),
    "citadel": ("dark_bishop.ogg", "", "Dark Bishop", "ARoachIFoundOnMyPillow", "dark-bishop"),
    "votive_arena": ("gladiator_lament_0.mp3", "", "Gladiator's Lament - Epic Tragic Music", "Sorth", "gladiators-lament-epic-tragic-music"),
    "throne": ("savior_of_humanity_cammy_remix.ogg", "", "Savior of Humanity (Cammy remix)", "northivanastan", "savior-of-humanity"),
    "fim": ("End_Credits_Theme_ogg.ogg", "", "End Credits Theme (Farewell)", "CleytonKauffman", "end-credits-theme"),
}


def fetch(name):
    os.makedirs(CACHE, exist_ok=True)
    local = os.path.join(CACHE, urllib.parse.unquote(name))
    if not os.path.exists(local):
        print("baixando", urllib.parse.unquote(name))
        with urllib.request.urlopen(FILES + name, timeout=120) as r, open(local, "wb") as f:
            f.write(r.read())
    return local


def main():
    os.makedirs(OUT, exist_ok=True)
    credits = ["# Música (todas CC0, OpenGameArt; licença conferida na página de cada faixa)", "",
               "| Tema | Faixa | Autor | Página |", "|---|---|---|---|"]
    for theme, (name, inner, title, author, page) in TRACKS.items():
        src = fetch(name)
        if inner:
            ext = os.path.splitext(inner)[1]
            dst = os.path.join(OUT, theme + ext)
            with zipfile.ZipFile(src) as z, z.open(inner) as i, open(dst, "wb") as o:
                shutil.copyfileobj(i, o)
        else:
            ext = os.path.splitext(urllib.parse.unquote(name))[1]
            dst = os.path.join(OUT, theme + ext)
            shutil.copyfile(src, dst)
        credits.append("| %s | %s | %s | https://opengameart.org/content/%s |" % (theme, title, author, page))
        print("%-10s -> %s (%.1f MB)" % (theme, os.path.basename(dst), os.path.getsize(dst) / 1048576))
    # tema que reusa a faixa de outro (Music.FILE_OF): mesma linha de crédito com o nome do tema
    for theme, src_theme in ALIASES.items():
        for line in list(credits):
            if line.startswith("| %s |" % src_theme):
                cells = line.split(" | ")
                cells[0] = "| " + theme
                cells[1] += " (reusa a faixa de %s)" % src_theme
                credits.append(" | ".join(cells))
    with open(os.path.join(OUT, "CREDITS.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(credits) + "\n")


## Music.FILE_OF: tema -> tema cuja faixa ele toca (sem arquivo próprio)
ALIASES = {"arena": "investida", "guerra": "kharzun"}

if __name__ == "__main__":
    main()
