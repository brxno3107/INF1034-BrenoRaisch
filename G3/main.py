import pygame, sys, os, time, math
from pygame.locals import QUIT, KEYDOWN, MOUSEBUTTONDOWN, MOUSEMOTION
os.chdir(os.path.dirname(os.path.abspath(__file__)))

#Vars de ambiente
pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption('Ctrl+Z')
clock = pygame.time.Clock()
fonte = pygame.font.SysFont("segoeui", 18)
cor_desktop = (0, 128, 128)
escala = 3
tile_size = 16 * escala
tileset = pygame.transform.scale_by(pygame.image.load("assets/tileset.png"), escala)
cursor_sheet = pygame.transform.scale_by(pygame.image.load("assets/cursor.png"), escala)

def corte(coluna):
    return (coluna * tile_size, 0, tile_size, tile_size)
cortes = {"[": corte(0), "=": corte(1), "]": corte(2), "#": corte(3), "_": corte(4), "P": corte(5), "e": corte(6)}
corte_botao, corte_botao_apertado, corte_porta_aberta = corte(7), corte(8), corte(10)
cortes_firewall = [corte(9), corte(11)]
cortes_disquete = [corte(12), corte(13)]
solidos = "[=]#_"
lista_fases = ["tutorial.txt", "fase1.txt", "fase2.txt"]
fase_atual = 0
largura_jogador, altura_jogador = 12 * escala, 17 * escala
largura_inimigo, altura_inimigo = 14 * escala, 11 * escala
velocidade_inimigo = 0.1
inimigos = []
def carregar_fase(nome):
    global mapa, limite_ctrlz, dialogos_fase, gatilhos_fase, cena_fase, cena_fim_fase, largura_mapa, altura_mapa, colliders, botoes, portas, checkpoints, erros, saidas, inicio_x, inicio_y, inimigos_base, ecos, cor_fundo_fase
    mapa, dialogos_fase, gatilhos_fase, cena_fase, cena_fim_fase = [], [], [], [], []
    limite_ctrlz = 3
    cor_fundo_fase = cor_desktop
    with open("fases/" + nome, encoding="utf-8") as arquivo:
        for linha in arquivo:
            if linha.startswith("limite="):
                limite_ctrlz = int(linha.split("=")[1])
            elif linha.startswith("fundo="):
                cor_fundo_fase = tuple(int(v) for v in linha.split("=")[1].split(","))
            elif linha.startswith("dialogo="):
                titulo_dialogo, texto_dialogo = linha.rstrip("\n")[len("dialogo="):].split("|", 1)
                dialogos_fase.append((titulo_dialogo, texto_dialogo.replace("\\n", "\n")))
            elif linha.startswith("gatilho="):
                coluna_gatilho, titulo_dialogo, texto_dialogo = linha.rstrip("\n")[len("gatilho="):].split("|", 2)
                gatilhos_fase.append((int(coluna_gatilho) * tile_size, titulo_dialogo, texto_dialogo.replace("\\n", "\n")))
            elif linha.startswith("cena="):
                personagem, fala = linha.rstrip("\n")[len("cena="):].split("|", 1)
                cena_fase.append((personagem, fala.replace("\\n", "\n")))
            elif linha.startswith("cena_fim="):
                personagem, fala = linha.rstrip("\n")[len("cena_fim="):].split("|", 1)
                cena_fim_fase.append((personagem, fala.replace("\\n", "\n")))
            elif linha.strip():
                mapa.append(linha.rstrip("\n"))
    largura_mapa = len(mapa[0]) * tile_size
    altura_mapa = len(mapa) * tile_size
    colliders, botoes, portas, checkpoints, erros, saidas, inimigos_base, ecos = [], [], [], [], [], [], [], []
    inicio_tile = (13, 1)
    for i in range(len(mapa)):
        for j in range(len(mapa[i])):
            if mapa[i][j] in solidos:
                colliders.append(pygame.Rect(j * tile_size, i * tile_size, tile_size, tile_size))
            elif mapa[i][j] in "123":
                botoes.append((pygame.Rect(j * tile_size, i * tile_size + 10 * escala, tile_size, 6 * escala), int(mapa[i][j])))
            elif mapa[i][j] in "ABC":
                portas.append((pygame.Rect(j * tile_size, i * tile_size, tile_size, tile_size), "ABC".index(mapa[i][j]) + 1))
            elif mapa[i][j] == "K":
                checkpoints.append(pygame.Rect(j * tile_size, i * tile_size, tile_size, tile_size))
            elif mapa[i][j] == "e":
                erros.append(pygame.Rect(j * tile_size, i * tile_size, tile_size, tile_size).inflate(-4 * escala, -4 * escala))
            elif mapa[i][j] == "S":
                inicio_tile = (i + 1, j)
            elif mapa[i][j] == "P":
                saidas.append(pygame.Rect(j * tile_size, i * tile_size, tile_size, tile_size))
            elif mapa[i][j] == "R":
                inimigos_base.append((j * tile_size + 3, (i + 1) * tile_size - altura_inimigo))
            elif mapa[i][j] == "E":
                ecos.append((j * tile_size + (tile_size - largura_jogador) / 2, (i + 1) * tile_size - altura_jogador))
    inicio_x, inicio_y = inicio_tile[1] * tile_size + (tile_size - largura_jogador) / 2, inicio_tile[0] * tile_size - altura_jogador
carregar_fase(lista_fases[fase_atual])
historia = []
if os.path.exists("fases/historia.txt"):
    with open("fases/historia.txt", encoding="utf-8") as arquivo:
        historia = [linha.rstrip("\n").replace("\\n", "\n") for linha in arquivo if linha.strip()]
historia_i = 0
historia_tempo = 0
frames_esq = [cursor_sheet.subsurface((largura_jogador * f, 0, largura_jogador, altura_jogador)) for f in range(4)]
frames_dir = [pygame.transform.flip(img, True, False) for img in frames_esq]
ciclo_andar = [1, 0, 2, 0]
frame_pulo = 3
pos_x, pos_y = inicio_x, inicio_y
vel_y = 0
no_chao = False
olhando_direita = True
velocidade = 0.3
gravidade = 0.0025
forca_pulo = 0.95
vel_max_queda = 1.2
i_ciclo = 0
anim_time = 0
mostrar_colliders = False
tempo_jogo = 0
tempo_rewind = 2000
gravacao = []
ultima_gravacao = []
flash_time = 0
fantasma = []
frames_copia = []
for img in frames_esq + frames_dir:
    copia = img.copy()
    copia.set_alpha(90)
    fantasma.append(copia)
    copia = img.copy()
    copia.fill((140, 190, 255, 255), special_flags=pygame.BLEND_RGBA_MULT)
    frames_copia.append(copia)
copia_gravacao = []
copia_inicio = 0
copia_i = 0
copia_terminou = False
usos_ctrlz = limite_ctrlz
aviso_time = 0
vida_max = 3
vida = vida_max
vidas_max = 3
vidas = vidas_max
invencivel = 0
vel_x = 0
empurrao_time = 0
checkpoint_x, checkpoint_y = inicio_x, inicio_y
checkpoint_ativo = None
fonte_hud = pygame.font.SysFont("tahoma", 15)
fonte_win = pygame.font.SysFont("microsoftsansserif", 15)
fonte_win_bold = pygame.font.SysFont("microsoftsansserif", 15, bold=True)
fonte_titulo = pygame.font.SysFont("microsoftsansserif", 44, bold=True)
fonte_dos = pygame.font.SysFont("lucidaconsole", 20)
def relevo(rect, afundado=False):
    x, y, r, b = rect.x, rect.y, rect.right - 1, rect.bottom - 1
    luz, escuro = ((0, 0, 0), (255, 255, 255)) if afundado else ((255, 255, 255), (0, 0, 0))
    pygame.draw.rect(screen, (192, 192, 192), rect)
    pygame.draw.lines(screen, luz, False, [(x, b), (x, y), (r, y)])
    pygame.draw.lines(screen, escuro, False, [(x, b), (r, b), (r, y)])
    if not afundado:
        pygame.draw.lines(screen, (128, 128, 128), False, [(x + 1, b - 1), (r - 1, b - 1), (r - 1, y + 1)])
def janela(rect, titulo, vermelha=False):
    relevo(rect)
    barra = pygame.Rect(rect.x + 3, rect.y + 3, rect.width - 6, 20)
    for k in range(barra.width):
        p = k / barra.width
        cor_barra = (int(128 + 80 * p), int(40 * p), int(40 * p)) if vermelha else (int(16 * p), int(132 * p), int(128 + 80 * p))
        pygame.draw.line(screen, cor_barra, (barra.x + k, barra.y), (barra.x + k, barra.bottom - 1))
    screen.blit(fonte_win_bold.render(titulo, False, (255, 255, 255)), (barra.x + 5, barra.y + 2))
    fechar = pygame.Rect(barra.right - 18, barra.y + 2, 16, 14)
    relevo(fechar)
    pygame.draw.line(screen, (0, 0, 0), (fechar.x + 4, fechar.y + 3), (fechar.right - 6, fechar.bottom - 5), 2)
    pygame.draw.line(screen, (0, 0, 0), (fechar.right - 6, fechar.y + 3), (fechar.x + 4, fechar.bottom - 5), 2)
def botao_win(rect, texto, foco):
    relevo(rect)
    img = fonte_win.render(texto, False, (0, 0, 0))
    screen.blit(img, img.get_rect(center=rect.center))
    if foco:
        pygame.draw.rect(screen, (0, 0, 0), rect, 1)
        for k in range(rect.x + 4, rect.right - 4, 2):
            screen.set_at((k, rect.y + 4), (0, 0, 0))
            screen.set_at((k, rect.bottom - 5), (0, 0, 0))
        for k in range(rect.y + 4, rect.bottom - 4, 2):
            screen.set_at((rect.x + 4, k), (0, 0, 0))
            screen.set_at((rect.right - 5, k), (0, 0, 0))
estado = "menu"
jogo_iniciado = False
foco_menu = 0
janela_menu = pygame.Rect(0, 0, 380, 300)
janela_menu.center = (screen.get_width() // 2, screen.get_height() // 2 - 20)
botoes_menu = [pygame.Rect(janela_menu.centerx - 60, janela_menu.y + 196 + 40 * k, 120, 30) for k in range(2)]
icones = [(pygame.transform.scale_by(tileset.subsurface(corte(5)), 0.75), "Meus Documentos"), (frames_esq[0], "Ctrl+Z.exe")]
icone_erro = tileset.subsurface(corte(6))
dialogos = []
gatilhos_disparados = set()
dialogo_tempo = 0
fundo_pausa = None
perdeu = False
venceu = False
vitoria_tempo = 0
tempo_inicio_fase = 0
resultado_fase = (0, 0, 0)
janela_vitoria = pygame.Rect(0, 0, 460, 270)
janela_vitoria.center = (screen.get_width() // 2, screen.get_height() // 2)
botoes_vitoria = [pygame.Rect(janela_vitoria.centerx - 140 + 150 * k, janela_vitoria.bottom - 44, 130, 30) for k in range(2)]
foco_derrota = 0
janela_derrota = pygame.Rect(0, 0, 440, 170)
janela_derrota.center = (screen.get_width() // 2, screen.get_height() // 2)
botoes_derrota = [pygame.Rect(janela_derrota.centerx - 140 + 150 * k, janela_derrota.bottom - 44, 130, 30) for k in range(2)]
janela_dialogo = pygame.Rect(0, 0, 620, 150)
janela_dialogo.midtop = (screen.get_width() // 2, 74)
botao_ok = pygame.Rect(janela_dialogo.right - 92, janela_dialogo.bottom - 40, 80, 28)
def quebrar_texto(texto, fonte_texto, largura):
    linhas = []
    for paragrafo in texto.split("\n"):
        linha = ""
        for palavra in paragrafo.split(" "):
            teste = palavra if not linha else linha + " " + palavra
            if fonte_texto.size(teste)[0] <= largura:
                linha = teste
            else:
                linhas.append(linha)
                linha = palavra
        linhas.append(linha)
    return linhas
def reiniciar_fase():
    global pos_x, pos_y, vel_y, vida, vidas, checkpoint_x, checkpoint_y, checkpoint_ativo, gravacao, copia_gravacao, usos_ctrlz, invencivel, empurrao_time, flash_time, aviso_time, olhando_direita, tempo_inicio_fase, inimigos
    tempo_inicio_fase = tempo_jogo
    inimigos = [[x_inimigo, y_inimigo, -1] for x_inimigo, y_inimigo in inimigos_base]
    pos_x, pos_y, vel_y = inicio_x, inicio_y, 0
    checkpoint_x, checkpoint_y = inicio_x, inicio_y
    checkpoint_ativo = None
    vida, vidas = vida_max, vidas_max
    gravacao, copia_gravacao = [], []
    usos_ctrlz = limite_ctrlz
    invencivel, empurrao_time, flash_time, aviso_time = 0, 0, 0, 0
    olhando_direita = True
cortes_borracha = [corte(14), corte(15)]
imagem_eco = frames_copia[0].copy()
imagem_eco.set_alpha(140)
cena_i = 0
cena_tempo = 0
cena_atual = []
cena_depois = "jogo"
retratos = {"Cursor": pygame.transform.scale_by(frames_dir[0], 2)}
retrato = pygame.transform.scale_by(frames_copia[4], 2)
retrato.set_alpha(150)
retratos["Eco"] = retrato
retrato = pygame.Surface((96, 96), pygame.SRCALPHA)
pygame.draw.circle(retrato, (0, 0, 0), (48, 48), 40)
pygame.draw.circle(retrato, (255, 255, 255), (48, 48), 38)
pygame.draw.circle(retrato, (0, 0, 160), (48, 48), 34)
letra_i = fonte_titulo.render("i", False, (255, 255, 255))
retrato.blit(letra_i, letra_i.get_rect(center=(48, 50)))
retratos["Sistema"] = retrato
retrato = pygame.Surface((96, 96), pygame.SRCALPHA)
cores_defrag = [(0, 0, 170), (0, 170, 170), (255, 255, 255), (0, 0, 170), (120, 120, 120)]
for linha_grade in range(8):
    for coluna_grade in range(8):
        cor_bloco = cores_defrag[(linha_grade * 5 + coluna_grade * 3) % len(cores_defrag)]
        if (linha_grade, coluna_grade) in ((3, 2), (3, 5)):
            cor_bloco = (220, 0, 0)
        pygame.draw.rect(retrato, cor_bloco, (coluna_grade * 12, linha_grade * 12, 11, 11))
retratos["Defrag"] = retrato
def comecar_fase():
    global estado, dialogos, dialogo_tempo, gatilhos_disparados, cena_i, cena_tempo, cena_atual, cena_depois
    reiniciar_fase()
    gatilhos_disparados = set()
    dialogo_tempo = 0
    cena_i, cena_tempo = 0, 0
    cena_atual, cena_depois = cena_fase, "jogo"
    if cena_fase:
        estado = "cena"
        dialogos = []
    else:
        estado = "jogo"
        dialogos = dialogos_fase[:]
while True:
    if estado == "menu":
        opcoes = ["Continuar" if jogo_iniciado else "Jogar", "Sair"]
        escolha = None
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_TAB):
                    foco_menu = (foco_menu + 1) % len(opcoes)
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    escolha = foco_menu
                if event.key == pygame.K_ESCAPE and jogo_iniciado:
                    escolha = 0
            if event.type == MOUSEMOTION:
                for k in range(len(botoes_menu)):
                    if botoes_menu[k].collidepoint(event.pos):
                        foco_menu = k
            if event.type == MOUSEBUTTONDOWN and event.button == 1:
                for k in range(len(botoes_menu)):
                    if botoes_menu[k].collidepoint(event.pos):
                        escolha = k
        if escolha == 0:
            if not jogo_iniciado:
                comecar_fase()
                if fase_atual == 0 and historia:
                    estado = "historia"
                    historia_i, historia_tempo = 0, 0
                    dialogos = []
            else:
                estado = "jogo"
            jogo_iniciado = True
        elif escolha == 1:
            pygame.quit()
            sys.exit()
        screen.fill(cor_desktop)
        for k in range(len(icones)):
            img, nome = icones[k]
            centro_x = 66
            topo = 24 + 90 * k
            screen.blit(img, img.get_rect(midtop=(centro_x, topo)))
            legenda = fonte_win.render(nome, False, (255, 255, 255))
            screen.blit(legenda, legenda.get_rect(midtop=(centro_x, topo + 46)))
        janela(janela_menu, "Ctrl+Z")
        titulo = fonte_titulo.render("Ctrl+Z", False, (0, 0, 128))
        screen.blit(titulo, titulo.get_rect(center=(janela_menu.centerx + 20, janela_menu.y + 70)))
        screen.blit(frames_dir[0], (janela_menu.centerx - titulo.get_width() // 2 - 40, janela_menu.y + 46))
        for k, frase in enumerate(["Um computador esquecido.", "Um cursor que ainda espera.", "Algumas coisas não deveriam ser desfeitas."]):
            linha = fonte_win.render(frase, False, (0, 0, 0))
            screen.blit(linha, linha.get_rect(center=(janela_menu.centerx, janela_menu.y + 112 + 20 * k)))
        pygame.draw.line(screen, (128, 128, 128), (janela_menu.x + 12, janela_menu.y + 180), (janela_menu.right - 13, janela_menu.y + 180))
        pygame.draw.line(screen, (255, 255, 255), (janela_menu.x + 12, janela_menu.y + 181), (janela_menu.right - 13, janela_menu.y + 181))
        for k in range(len(opcoes)):
            botao_win(botoes_menu[k], opcoes[k], foco_menu == k)
        barra_tarefas = pygame.Rect(0, screen.get_height() - 30, screen.get_width(), 30)
        relevo(barra_tarefas)
        iniciar = pygame.Rect(4, barra_tarefas.y + 4, 70, 22)
        relevo(iniciar)
        screen.blit(fonte_win_bold.render("Iniciar", False, (0, 0, 0)), (iniciar.x + 12, iniciar.y + 3))
        relogio = pygame.Rect(barra_tarefas.right - 70, barra_tarefas.y + 4, 66, 22)
        relevo(relogio, True)
        hora = fonte_win.render(time.strftime("%H:%M"), False, (0, 0, 0))
        screen.blit(hora, hora.get_rect(center=relogio.center))
        pygame.display.update()
        clock.tick(60)
        continue
    if estado == "historia":
        avancar = False
        pular = False
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                avancar = True
            if event.type == KEYDOWN and event.key == pygame.K_ESCAPE:
                pular = True
            if event.type == MOUSEBUTTONDOWN and event.button == 1:
                avancar = True
        historia_tempo = historia_tempo + clock.tick(60)
        linhas_historia = quebrar_texto(historia[historia_i], fonte_dos, 620)
        total_letras = sum(len(l) for l in linhas_historia)
        letras = min(total_letras, int(historia_tempo / 35))
        if avancar and letras < total_letras:
            historia_tempo = total_letras * 35
            letras = total_letras
        elif avancar or pular:
            historia_i = historia_i + 1
            historia_tempo = 0
            if pular or historia_i >= len(historia):
                estado = "cena" if cena_fase else "jogo"
                dialogos = [] if cena_fase else dialogos_fase[:]
                dialogo_tempo = 0
            continue
        screen.fill((0, 0, 0))
        topo_historia = screen.get_height() // 2 - 14 * len(linhas_historia)
        restantes = letras
        fim_x, fim_y = 90, topo_historia
        for k, linha_texto in enumerate(linhas_historia):
            parte = linha_texto[:max(0, restantes)]
            if restantes > 0 or k == 0:
                imagem_linha = fonte_dos.render(parte, True, (192, 192, 192))
                screen.blit(imagem_linha, (90, topo_historia + 28 * k))
                fim_x, fim_y = 90 + imagem_linha.get_width(), topo_historia + 28 * k
            restantes = restantes - len(linha_texto)
        if (historia_tempo // 400) % 2 == 0:
            screen.blit(fonte_dos.render("_", True, (192, 192, 192)), (fim_x + 2, fim_y))
        screen.blit(fonte_hud.render(f"{historia_i + 1}/{len(historia)}", True, (90, 90, 90)), (screen.get_width() - 60, 20))
        screen.blit(fonte_hud.render("ENTER continuar     ESC pular", True, (90, 90, 90)), (90, screen.get_height() - 50))
        pygame.display.update()
        continue
    if estado == "cena":
        avancar = False
        pular = False
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                avancar = True
            if event.type == KEYDOWN and event.key == pygame.K_ESCAPE:
                pular = True
            if event.type == MOUSEBUTTONDOWN and event.button == 1:
                avancar = True
        cena_tempo = cena_tempo + clock.tick(60)
        personagem, fala = cena_atual[cena_i]
        vilao = personagem == "Defrag"
        caixa_fala = pygame.Rect(50, 400, 700, 150)
        linhas_fala = quebrar_texto(fala, fonte_win, caixa_fala.width - 40)
        total_letras = sum(len(l) for l in linhas_fala)
        letras = min(total_letras, int(cena_tempo / 30))
        if avancar and letras < total_letras:
            cena_tempo = total_letras * 30
            letras = total_letras
        elif avancar or pular:
            cena_i = cena_i + 1
            cena_tempo = 0
            if pular or cena_i >= len(cena_atual):
                estado = cena_depois
                if cena_depois == "jogo":
                    dialogos = dialogos_fase[:]
                    dialogo_tempo = 0
                else:
                    vitoria_tempo = 0
                    foco_derrota = 0
            continue
        screen.fill((0, 40, 40))
        caixa_retrato = pygame.Rect(50 if personagem == "Cursor" else 590, 200, 160, 180)
        janela(caixa_retrato, personagem, vilao)
        imagem_retrato = retratos.get(personagem, retratos["Sistema"])
        screen.blit(imagem_retrato, imagem_retrato.get_rect(center=(caixa_retrato.centerx, caixa_retrato.centery + 10)))
        janela(caixa_fala, personagem, vilao)
        restantes = letras
        for k, linha_texto in enumerate(linhas_fala):
            parte = linha_texto[:max(0, restantes)]
            restantes = restantes - len(linha_texto)
            screen.blit(fonte_win.render(parte, False, (180, 0, 0) if vilao else (0, 0, 0)), (caixa_fala.x + 20, caixa_fala.y + 38 + 20 * k))
        screen.blit(fonte_hud.render(f"{cena_i + 1}/{len(cena_atual)}", True, (120, 160, 160)), (screen.get_width() - 60, 20))
        screen.blit(fonte_hud.render("ENTER continuar     ESC pular", True, (120, 160, 160)), (50, screen.get_height() - 36))
        pygame.display.update()
        continue
    if estado == "dialogo":
        avancar = False
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                avancar = True
            if event.type == MOUSEBUTTONDOWN and event.button == 1:
                avancar = True
        dialogo_tempo = dialogo_tempo + clock.tick(60)
        titulo_dialogo, texto_dialogo = dialogos[0]
        linhas_dialogo = quebrar_texto(texto_dialogo, fonte_win, janela_dialogo.width - 90)
        total_letras = sum(len(l) for l in linhas_dialogo)
        letras = min(total_letras, int(dialogo_tempo / 25))
        if avancar and letras < total_letras:
            dialogo_tempo = total_letras * 25
            letras = total_letras
        elif avancar:
            dialogos.pop(0)
            dialogo_tempo = 0
            if not dialogos:
                estado = "jogo"
                continue
            titulo_dialogo, texto_dialogo = dialogos[0]
            linhas_dialogo = quebrar_texto(texto_dialogo, fonte_win, janela_dialogo.width - 90)
            letras = 0
        screen.blit(fundo_pausa, (0, 0))
        janela(janela_dialogo, titulo_dialogo)
        centro_icone = (janela_dialogo.x + 36, janela_dialogo.y + 58)
        pygame.draw.circle(screen, (0, 0, 0), centro_icone, 17)
        pygame.draw.circle(screen, (255, 255, 255), centro_icone, 16)
        pygame.draw.circle(screen, (0, 0, 160), centro_icone, 14)
        letra_i = fonte_win_bold.render("i", False, (255, 255, 255))
        screen.blit(letra_i, letra_i.get_rect(center=centro_icone))
        restantes = letras
        for k, linha_texto in enumerate(linhas_dialogo):
            parte = linha_texto[:max(0, restantes)]
            restantes = restantes - len(linha_texto)
            screen.blit(fonte_win.render(parte, False, (0, 0, 0)), (janela_dialogo.x + 66, janela_dialogo.y + 36 + 20 * k))
        if letras >= sum(len(l) for l in linhas_dialogo):
            botao_win(botao_ok, "OK", True)
        pygame.display.update()
        continue
    if estado == "derrota":
        escolha = None
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == KEYDOWN:
                if event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_TAB):
                    foco_derrota = 1 - foco_derrota
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    escolha = foco_derrota
            if event.type == MOUSEMOTION:
                for k in range(2):
                    if botoes_derrota[k].collidepoint(event.pos):
                        foco_derrota = k
            if event.type == MOUSEBUTTONDOWN and event.button == 1:
                for k in range(2):
                    if botoes_derrota[k].collidepoint(event.pos):
                        escolha = k
        if escolha is not None:
            reiniciar_fase()
            if escolha == 0:
                estado = "jogo"
            else:
                estado = "menu"
                jogo_iniciado = False
                foco_menu = 0
            continue
        screen.blit(fundo_pausa, (0, 0))
        janela(janela_derrota, "Ctrl+Z.exe")
        screen.blit(icone_erro, (janela_derrota.x + 18, janela_derrota.y + 38))
        for k, frase in enumerate(["Ctrl+Z.exe executou uma operação ilegal", "e será finalizado.", "", "Vidas restantes: 0"]):
            screen.blit(fonte_win.render(frase, False, (0, 0, 0)), (janela_derrota.x + 80, janela_derrota.y + 40 + 18 * k))
        for k, texto_botao in enumerate(["Tentar de novo", "Menu principal"]):
            botao_win(botoes_derrota[k], texto_botao, foco_derrota == k)
        pygame.display.update()
        clock.tick(60)
        continue
    if estado == "vitoria":
        escolha = None
        vitoria_tempo = vitoria_tempo + clock.tick(60)
        proxima = fase_atual + 1 < len(lista_fases)
        progresso = min(1, vitoria_tempo / 1500)
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == KEYDOWN:
                if progresso < 1 and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    vitoria_tempo = 1500
                elif event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_TAB):
                    foco_derrota = 1 - foco_derrota
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    escolha = foco_derrota
            if progresso >= 1 and event.type == MOUSEMOTION:
                for k in range(2):
                    if botoes_vitoria[k].collidepoint(event.pos):
                        foco_derrota = k
            if progresso >= 1 and event.type == MOUSEBUTTONDOWN and event.button == 1:
                for k in range(2):
                    if botoes_vitoria[k].collidepoint(event.pos):
                        escolha = k
        if escolha is not None:
            if proxima:
                fase_atual = fase_atual + 1
                carregar_fase(lista_fases[fase_atual])
            if escolha == 0:
                comecar_fase()
            else:
                reiniciar_fase()
                estado = "menu"
                jogo_iniciado = False
                foco_menu = 0
            continue
        screen.blit(fundo_pausa, (0, 0))
        janela(janela_vitoria, "Copiando...")
        pasta = tileset.subsurface(corte(5))
        screen.blit(pasta, (janela_vitoria.x + 40, janela_vitoria.y + 34))
        screen.blit(pasta, (janela_vitoria.right - 88, janela_vitoria.y + 34))
        if progresso < 1:
            papel_x = janela_vitoria.x + 90 + (janela_vitoria.width - 228) * ((vitoria_tempo % 500) / 500)
            pygame.draw.rect(screen, (255, 255, 255), (papel_x, janela_vitoria.y + 46, 14, 18))
            pygame.draw.rect(screen, (0, 0, 0), (papel_x, janela_vitoria.y + 46, 14, 18), 1)
        screen.blit(fonte_win.render("Salvando memória em C:\\Meus Documentos...", False, (0, 0, 0)), (janela_vitoria.x + 20, janela_vitoria.y + 92))
        barra_copia = pygame.Rect(janela_vitoria.x + 20, janela_vitoria.y + 114, janela_vitoria.width - 40, 20)
        relevo(barra_copia, True)
        for k in range(int(progresso * ((barra_copia.width - 6) // 14))):
            pygame.draw.rect(screen, (0, 0, 128), (barra_copia.x + 3 + k * 14, barra_copia.y + 3, 12, barra_copia.height - 6))
        if progresso >= 1:
            segundos, usados, restantes = resultado_fase
            screen.blit(fonte_win_bold.render("Fase concluída!", False, (0, 0, 128)), (janela_vitoria.x + 20, janela_vitoria.y + 146))
            for k, frase in enumerate([f"Tempo: {segundos:.1f} s".replace(".", ","), f"CTRL+Z usados: {usados} de {limite_ctrlz}", f"Vidas restantes: {restantes}"]):
                screen.blit(fonte_win.render(frase, False, (0, 0, 0)), (janela_vitoria.x + 20, janela_vitoria.y + 168 + 18 * k))
            for k, texto_botao in enumerate(["Próxima fase" if proxima else "Jogar de novo", "Menu principal"]):
                botao_win(botoes_vitoria[k], texto_botao, foco_derrota == k)
        pygame.display.update()
        continue
    perdeu = False
    venceu = False
    for event in pygame.event.get():
        if event.type == QUIT:
            pygame.quit()
            sys.exit()
        if event.type == KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w) and no_chao:
                vel_y = -forca_pulo
            if event.key == pygame.K_F1:
                mostrar_colliders = not mostrar_colliders
            if event.key == pygame.K_ESCAPE:
                estado = "menu"
                foco_menu = 0
            if event.key == pygame.K_z and event.mod & pygame.KMOD_CTRL and gravacao and usos_ctrlz == 0:
                aviso_time = 1500
            elif event.key == pygame.K_z and event.mod & pygame.KMOD_CTRL and gravacao:
                usos_ctrlz = usos_ctrlz - 1
                ultima_gravacao = gravacao[:]
                _, pos_x, pos_y, vel_y, olhando_direita, _ = gravacao[0]
                gravacao = [gravacao[0]]
                flash_time = 150
                copia_gravacao = ultima_gravacao
                copia_inicio = tempo_jogo
                copia_i = 0
                copia_terminou = False
                _, copia_x, copia_y, copia_vel_y, copia_dir, copia_frame = copia_gravacao[0]
    clock.tick(60)
    dt = min(clock.get_time(), 50)
    tempo_jogo = tempo_jogo + dt
    corpos = [pygame.Rect(pos_x, pos_y, largura_jogador, altura_jogador)]
    if copia_gravacao:
        corpos.append(pygame.Rect(copia_x, copia_y, largura_jogador, altura_jogador))
    canais_ativos = set()
    botoes_apertados = []
    for botao, canal in botoes:
        for corpo in corpos:
            if botao.colliderect(corpo):
                canais_ativos.add(canal)
                botoes_apertados.append(botao)
    solidos_frame = colliders[:]
    for porta, canal in portas:
        ocupada = False
        for corpo in corpos:
            if porta.colliderect(corpo):
                ocupada = True
        if canal not in canais_ativos and not ocupada:
            solidos_frame.append(porta)
    keys = pygame.key.get_pressed()
    andando = False
    old_pos_x = pos_x
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        pos_x = pos_x + velocidade * dt
        olhando_direita = True
        andando = True
    elif keys[pygame.K_LEFT] or keys[pygame.K_a]:
        pos_x = pos_x - velocidade * dt
        olhando_direita = False
        andando = True
    if empurrao_time > 0:
        pos_x = pos_x + vel_x * dt
        empurrao_time = empurrao_time - dt
    pos_x = max(0, min(pos_x, largura_mapa - largura_jogador))
    collider_jogador = pygame.Rect(pos_x, pos_y, largura_jogador, altura_jogador)
    for collider in solidos_frame:
        if collider_jogador.colliderect(collider):
            if pos_x > old_pos_x:
                pos_x = collider.left - largura_jogador
            else:
                pos_x = collider.right
            collider_jogador.x = pos_x
    vel_y = min(vel_y + gravidade * dt, vel_max_queda)
    pos_y = pos_y + vel_y * dt
    collider_jogador = pygame.Rect(pos_x, pos_y, largura_jogador, altura_jogador)
    for collider in solidos_frame:
        if collider_jogador.colliderect(collider):
            if vel_y > 0:
                pos_y = collider.top - altura_jogador
            else:
                pos_y = collider.bottom
            vel_y = 0
            collider_jogador.y = pos_y
    pe = collider_jogador.move(0, 1)
    no_chao = False
    for collider in solidos_frame:
        if pe.colliderect(collider):
            no_chao = True
    for inimigo in inimigos:
        x_novo = inimigo[0] + inimigo[2] * velocidade_inimigo * dt
        corpo_inimigo = pygame.Rect(x_novo, inimigo[1], largura_inimigo, altura_inimigo)
        frente_x = corpo_inimigo.right if inimigo[2] > 0 else corpo_inimigo.left - 2
        chao_frente = pygame.Rect(frente_x, corpo_inimigo.bottom, 2, 2)
        bateu = False
        for collider in solidos_frame:
            if corpo_inimigo.colliderect(collider):
                bateu = True
        tem_chao = False
        for collider in solidos_frame:
            if chao_frente.colliderect(collider):
                tem_chao = True
        if bateu or not tem_chao:
            inimigo[2] = -inimigo[2]
        else:
            inimigo[0] = x_novo
    for checkpoint in checkpoints:
        if collider_jogador.colliderect(checkpoint) and checkpoint_ativo != checkpoint:
            checkpoint_ativo = checkpoint
            checkpoint_x = checkpoint.x + (tile_size - largura_jogador) / 2
            checkpoint_y = checkpoint.bottom - altura_jogador
    for saida in saidas:
        if collider_jogador.colliderect(saida):
            venceu = True
    for k in range(len(gatilhos_fase)):
        x_gatilho, titulo_gatilho, texto_gatilho = gatilhos_fase[k]
        if k not in gatilhos_disparados and collider_jogador.centerx >= x_gatilho:
            gatilhos_disparados.add(k)
            dialogos.append((titulo_gatilho, texto_gatilho))
    if invencivel > 0:
        invencivel = invencivel - dt
    else:
        perigos = [porta for porta, canal in portas if porta in solidos_frame] + erros + [pygame.Rect(x_inimigo, y_inimigo, largura_inimigo, altura_inimigo) for x_inimigo, y_inimigo, _ in inimigos]
        for perigo in perigos:
            if collider_jogador.inflate(6, 0).colliderect(perigo):
                vida = vida - 1
                invencivel = 1000
                vel_x = -0.45 if perigo.centerx > collider_jogador.centerx else 0.45
                empurrao_time = 180
                vel_y = -0.5
                break
    if pos_y > altura_mapa or vida <= 0:
        vidas = vidas - 1
        if vidas <= 0:
            perdeu = True
        pos_x, pos_y, vel_y = checkpoint_x, checkpoint_y, 0
        vida = vida_max
        invencivel = 1000
        empurrao_time = 0
        gravacao = []
        copia_gravacao = []
        usos_ctrlz = limite_ctrlz
        inimigos = [[x_inimigo, y_inimigo, -1] for x_inimigo, y_inimigo in inimigos_base]
    if not no_chao:
        frame_atual = frame_pulo
    elif andando:
        anim_time = anim_time + dt
        if anim_time / 1000 > 0.1:
            i_ciclo = (i_ciclo + 1) % len(ciclo_andar)
            anim_time = 0
        frame_atual = ciclo_andar[i_ciclo]
    else:
        i_ciclo = 0
        frame_atual = 0
    gravacao.append((tempo_jogo, pos_x, pos_y, vel_y, olhando_direita, frame_atual))
    while gravacao[0][0] < tempo_jogo - tempo_rewind:
        gravacao.pop(0)
    if copia_gravacao and not copia_terminou:
        tempo_copia = copia_gravacao[0][0] + tempo_jogo - copia_inicio
        while copia_i < len(copia_gravacao) - 1 and copia_gravacao[copia_i + 1][0] <= tempo_copia:
            copia_i = copia_i + 1
        _, copia_x, copia_y, copia_vel_y, copia_dir, copia_frame = copia_gravacao[copia_i]
        if copia_i == len(copia_gravacao) - 1:
            copia_terminou = True
    elif copia_gravacao:
        copia_frame = 0
        copia_vel_y = min(copia_vel_y + gravidade * dt, vel_max_queda)
        copia_y = copia_y + copia_vel_y * dt
        collider_copia = pygame.Rect(copia_x, copia_y, largura_jogador, altura_jogador)
        for collider in solidos_frame:
            if collider_copia.colliderect(collider):
                if copia_vel_y > 0:
                    copia_y = collider.top - altura_jogador
                else:
                    copia_y = collider.bottom
                copia_vel_y = 0
                collider_copia.y = copia_y
        if copia_y > altura_mapa:
            copia_gravacao = []
    cam_x = pos_x + largura_jogador / 2 - screen.get_width() / 2
    cam_y = pos_y + altura_jogador / 2 - screen.get_height() / 2
    cam_x = max(0, min(cam_x, largura_mapa - screen.get_width()))
    cam_y = max(0, min(cam_y, altura_mapa - screen.get_height()))
    screen.fill(cor_fundo_fase)
    for i in range(len(mapa)):
        for j in range(len(mapa[i])):
            letra = mapa[i][j]
            if letra in cortes:
                screen.blit(tileset, (j * tile_size - cam_x, i * tile_size - cam_y), cortes[letra])
    for botao, canal in botoes:
        screen.blit(tileset, (botao.x - cam_x, botao.y - 10 * escala - cam_y), corte_botao_apertado if botao in botoes_apertados else corte_botao)
    for porta, canal in portas:
        frame_fogo = (int(tempo_jogo // 150) + porta.y // tile_size) % 2
        screen.blit(tileset, (porta.x - cam_x, porta.y - cam_y), cortes_firewall[frame_fogo] if porta in solidos_frame else corte_porta_aberta)
    _, volta_x, volta_y, _, volta_dir, volta_frame = gravacao[0]
    screen.blit(fantasma[volta_frame + 4 * volta_dir], (volta_x - cam_x, volta_y - cam_y))
    if copia_gravacao:
        screen.blit(frames_copia[copia_frame + 4 * copia_dir], (copia_x - cam_x, copia_y - cam_y))
    for checkpoint in checkpoints:
        screen.blit(tileset, (checkpoint.x - cam_x, checkpoint.y - cam_y), cortes_disquete[checkpoint == checkpoint_ativo])
    for x_inimigo, y_inimigo, direcao in inimigos:
        imagem_inimigo = tileset.subsurface(cortes_borracha[int(tempo_jogo // 200) % 2])
        if direcao > 0:
            imagem_inimigo = pygame.transform.flip(imagem_inimigo, True, False)
        screen.blit(imagem_inimigo, (x_inimigo - 3 - cam_x, y_inimigo + altura_inimigo - tile_size - cam_y))
    for x_eco, y_eco in ecos:
        pulo_eco = abs(math.sin(tempo_jogo / 350)) * 40
        screen.blit(imagem_eco, (x_eco - cam_x, y_eco - pulo_eco - cam_y))
    frames = frames_dir if olhando_direita else frames_esq
    if invencivel <= 0 or int(tempo_jogo // 100) % 2 == 0:
        screen.blit(frames[frame_atual], (pos_x - cam_x, pos_y - cam_y))
    if mostrar_colliders:
        for collider in solidos_frame:
            pygame.draw.rect(screen, (0, 0, 255), collider.move(-cam_x, -cam_y), 2)
        pygame.draw.rect(screen, (255, 0, 0), collider_jogador.move(-cam_x, -cam_y), 2)
    if flash_time > 0:
        flash = pygame.Surface(screen.get_size())
        flash.fill((255, 255, 255))
        flash.set_alpha(int(180 * flash_time / 150))
        screen.blit(flash, (0, 0))
        flash_time = flash_time - dt
    screen.blit(fonte.render("← → andar   ESPAÇO pular   CTRL+Z desfazer   ESC menu", True, (255, 255, 255)), (12, 8))
    texto_hud = fonte_hud.render(f"Memória de desfazer: {usos_ctrlz}", True, (0, 0, 0))
    caixa_hud = pygame.Rect(screen.get_width() - texto_hud.get_width() - 30, 8, texto_hud.get_width() + 20, 26)
    pygame.draw.rect(screen, (192, 192, 192), caixa_hud)
    pygame.draw.lines(screen, (255, 255, 255), False, [caixa_hud.bottomleft, caixa_hud.topleft, caixa_hud.topright])
    pygame.draw.lines(screen, (0, 0, 0), False, [caixa_hud.topright, caixa_hud.bottomright, caixa_hud.bottomleft])
    screen.blit(texto_hud, (caixa_hud.x + 10, caixa_hud.y + 4))
    caixa_vida = pygame.Rect(caixa_hud.x, caixa_hud.bottom + 6, caixa_hud.width, 26)
    relevo(caixa_vida)
    screen.blit(fonte_hud.render(f"Vida   x{vidas}", True, (0, 0, 0)), (caixa_vida.x + 10, caixa_vida.y + 4))
    barra_vida = pygame.Rect(caixa_vida.right - 96, caixa_vida.y + 5, 86, 16)
    relevo(barra_vida, True)
    largura_bloco = (barra_vida.width - 4) // vida_max
    for k in range(vida):
        pygame.draw.rect(screen, (0, 0, 128), (barra_vida.x + 3 + k * largura_bloco, barra_vida.y + 3, largura_bloco - 2, barra_vida.height - 6))
    if aviso_time > 0:
        texto_aviso = fonte_hud.render("Não é possível desfazer: memória insuficiente.", True, (255, 255, 255))
        caixa_aviso = pygame.Rect(0, 0, texto_aviso.get_width() + 30, 36)
        caixa_aviso.center = (screen.get_width() // 2, 70)
        pygame.draw.rect(screen, (170, 0, 0), caixa_aviso)
        pygame.draw.rect(screen, (0, 0, 0), caixa_aviso, 1)
        screen.blit(texto_aviso, (caixa_aviso.x + 15, caixa_aviso.y + 9))
        aviso_time = aviso_time - dt
    if estado == "jogo" and (perdeu or venceu or dialogos):
        fundo_pausa = screen.copy()
        if perdeu or venceu:
            escurecer = pygame.Surface(screen.get_size())
            escurecer.set_alpha(140)
            fundo_pausa.blit(escurecer, (0, 0))
            estado = "derrota" if perdeu else "vitoria"
            foco_derrota = 0
            vitoria_tempo = 0
            resultado_fase = ((tempo_jogo - tempo_inicio_fase) / 1000, limite_ctrlz - usos_ctrlz, vidas)
            if not perdeu and cena_fim_fase:
                estado = "cena"
                cena_atual, cena_depois = cena_fim_fase, "vitoria"
                cena_i, cena_tempo = 0, 0
        else:
            estado = "dialogo"
            dialogo_tempo = 0
    pygame.display.update()
