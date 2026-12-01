
import pygame, sys, os, time, math, random
from pygame.locals import QUIT, KEYDOWN, MOUSEBUTTONDOWN, MOUSEMOTION
os.chdir(os.path.dirname(os.path.abspath(__file__)))
pygame.init()
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption('Ctrl+Z')
clock = pygame.time.Clock()
fonte = pygame.font.SysFont("segoeui", 18)
corDesktop = (0, 128, 128)
escala = 3
tileSize = 16 * escala
tileset = pygame.transform.scale_by(pygame.image.load("assets/tileset.png"), escala)
cursorSheet = pygame.transform.scale_by(pygame.image.load("assets/cursor.png"), escala)
######################################################################################################
#Cortes do tileset --> cortes para desenhar cada tile do mapa
def corte(coluna):
    return (coluna * tileSize, 0, tileSize, tileSize)
cortes = {"[": corte(0), "=": corte(1), "]": corte(2), "#": corte(3), "_": corte(4), "P": corte(5), "e": corte(6)}
corteBotao, corteBotaoApertado, cortePortaAberta = corte(7), corte(8), corte(10)
cortesFirewall = [corte(9), corte(11)]
cortesDisquete = [corte(12), corte(13)]
solidos = "[=]#_"
#Fases, jogador e inimigos
listaFases = ["tutorial.txt", "fase1.txt", "fase2.txt", "fase3.txt", "fase4.txt"]
faseAtual = 0
larguraJogador, alturaJogador = 12 * escala, 17 * escala
larguraInimigo, alturaInimigo = 14 * escala, 11 * escala
velocidadeInimigo = 0.1
inimigos = []

#Le o txt da fase: cabecalho (limite, fundo, dialogos, cenas) e mapa
def carregarFase(nome):
    global mapa, limiteCtrlz, maxCopias, dialogosFase, gatilhosFase, cenaFase, cenaFimFase, larguraMapa, alturaMapa, colliders, botoes, portas, checkpoints, erros, saidas, inicioX, inicioY, inimigosBase, ecos, corFundoFase, colunaArena, finalA, finalB, arquivosBase, arquivosFase
    mapa, dialogosFase, gatilhosFase, cenaFase, cenaFimFase, finalA, finalB, arquivosFase = [], [], [], [], [], [], [], []
    colunaArena = None
    limiteCtrlz = 3
    maxCopias = 1
    corFundoFase = corDesktop
    with open("fases/" + nome, encoding="utf-8") as arquivo:
        for linha in arquivo:
            if linha.startswith("limite="):
                limiteCtrlz = int(linha.split("=")[1])
            elif linha.startswith("copias="):
                maxCopias = int(linha.split("=")[1])
            elif linha.startswith("arquivo="):
                arquivosFase.append(linha.split("=")[1].strip())
            elif linha.startswith("fundo="):
                corFundoFase = tuple(int(v) for v in linha.split("=")[1].split(","))
            elif linha.startswith("dialogo="):
                tituloDialogo, textoDialogo = linha.rstrip("\n")[len("dialogo="):].split("|", 1)
                dialogosFase.append((tituloDialogo, textoDialogo.replace("\\n", "\n")))
            elif linha.startswith("gatilho="):
                colunaGatilho, tituloDialogo, textoDialogo = linha.rstrip("\n")[len("gatilho="):].split("|", 2)
                gatilhosFase.append((int(colunaGatilho) * tileSize, tituloDialogo, textoDialogo.replace("\\n", "\n")))
            elif linha.startswith("cena="):
                personagem, fala = linha.rstrip("\n")[len("cena="):].split("|", 1)
                cenaFase.append((personagem, fala.replace("\\n", "\n")))
            elif linha.startswith("cena_fim="):
                personagem, fala = linha.rstrip("\n")[len("cena_fim="):].split("|", 1)
                cenaFimFase.append((personagem, fala.replace("\\n", "\n")))
            elif linha.startswith("final="):
                colunaArena = int(linha.split("=")[1])
            elif linha.startswith("final_a=") or linha.startswith("final_b="):
                personagem, fala = linha.rstrip("\n")[len("final_a="):].split("|", 1)
                (finalA if linha.startswith("final_a=") else finalB).append((personagem, fala.replace("\\n", "\n")))
            elif linha.strip():
                mapa.append(linha.rstrip("\n"))
    larguraMapa = len(mapa[0]) * tileSize
    alturaMapa = len(mapa) * tileSize
    #Transforma cada letra do mapa em objeto do jogo
    colliders, botoes, portas, checkpoints, erros, saidas, inimigosBase, ecos, arquivosBase = [], [], [], [], [], [], [], [], []
    inicioTile = (13, 1)
    for i in range(len(mapa)):
        for j in range(len(mapa[i])):
            if mapa[i][j] in solidos:
                colliders.append(pygame.Rect(j * tileSize, i * tileSize, tileSize, tileSize))
            elif mapa[i][j] in "123456":
                botoes.append((pygame.Rect(j * tileSize, i * tileSize + 10 * escala, tileSize, 6 * escala), int(mapa[i][j])))
            elif mapa[i][j] in "ABCDEF":
                portas.append((pygame.Rect(j * tileSize, i * tileSize, tileSize, tileSize), "ABCDEF".index(mapa[i][j]) + 1))
            elif mapa[i][j] == "K":
                checkpoints.append(pygame.Rect(j * tileSize, i * tileSize, tileSize, tileSize))
            elif mapa[i][j] == "e":
                erros.append(pygame.Rect(j * tileSize, i * tileSize, tileSize, tileSize).inflate(-4 * escala, -4 * escala))
            elif mapa[i][j] == "S":
                inicioTile = (i + 1, j)
            elif mapa[i][j] == "P":
                saidas.append(pygame.Rect(j * tileSize, i * tileSize, tileSize, tileSize))
            elif mapa[i][j] == "R":
                inimigosBase.append((j * tileSize + 3, (i + 1) * tileSize - alturaInimigo))
            elif mapa[i][j] == "M":
                arquivosBase.append(pygame.Rect(j * tileSize, i * tileSize, tileSize, tileSize))
            elif mapa[i][j] == "O":
                ecos.append((j * tileSize + (tileSize - larguraJogador) / 2, (i + 1) * tileSize - alturaJogador))
    inicioX, inicioY = inicioTile[1] * tileSize + (tileSize - larguraJogador) / 2, inicioTile[0] * tileSize - alturaJogador
carregarFase(listaFases[faseAtual])

#Texto da historia de abertura (meio q introducao da lore)
historia = []
if os.path.exists("fases/historia.txt"):
    with open("fases/historia.txt", encoding="utf-8") as arquivo:
        historia = [linha.rstrip("\n").replace("\\n", "\n") for linha in arquivo if linha.strip()]
historiaI = 0
historiaTempo = 0

#Jogador: sprites e fisica
framesEsq = [cursorSheet.subsurface((larguraJogador * f, 0, larguraJogador, alturaJogador)) for f in range(4)]
framesDir = [pygame.transform.flip(img, True, False) for img in framesEsq]
cicloAndar = [1, 0, 2, 0]
framePulo = 3
posX, posY = inicioX, inicioY
velY = 0
noChao = False
olhandoDireita = True
velocidade = 0.3
gravidade = 0.0025
forcaPulo = 0.95
velMaxQueda = 1.2
iCiclo = 0
animTime = 0
mostrarColliders = False
tempoJogo = 0
#Ctrl+Z: gravacao, fantasma e cópia
tempoRewind = 2000
gravacao = []
ultimaGravacao = []
flashTime = 0
fantasma = []
framesCopia = []
for img in framesEsq + framesDir:
    copia = img.copy()
    copia.set_alpha(90)
    fantasma.append(copia)
    copia = img.copy()
    copia.fill((140, 190, 255, 255), special_flags=pygame.BLEND_RGBA_MULT)
    framesCopia.append(copia)
copias = []
usosCtrlz = limiteCtrlz
avisoTime = 0
#Vida, vidas e checkpoint
vidaMax = 3
vida = vidaMax
vidasMax = 3
vidas = vidasMax
invencivel = 0
velX = 0
empurraoTime = 0
checkpointX, checkpointY = inicioX, inicioY
checkpointAtivo = None
#Fontes e desenho estilo Windows 95
fonteHud = pygame.font.SysFont("tahoma", 15)
fonteWin = pygame.font.SysFont("microsoftsansserif", 15)
fonteWinBold = pygame.font.SysFont("microsoftsansserif", 15, bold=True)
fonteTitulo = pygame.font.SysFont("microsoftsansserif", 44, bold=True)
fonteDos = pygame.font.SysFont("lucidaconsole", 20)
####################################################################################################
#fncoes de desenho de janelas e botoes estilo Windows 95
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
        corBarra = (int(128 + 80 * p), int(40 * p), int(40 * p)) if vermelha else (int(16 * p), int(132 * p), int(128 + 80 * p))
        pygame.draw.line(screen, corBarra, (barra.x + k, barra.y), (barra.x + k, barra.bottom - 1))
    screen.blit(fonteWinBold.render(titulo, False, (255, 255, 255)), (barra.x + 5, barra.y + 2))
    fechar = pygame.Rect(barra.right - 18, barra.y + 2, 16, 14)
    relevo(fechar)
    pygame.draw.line(screen, (0, 0, 0), (fechar.x + 4, fechar.y + 3), (fechar.right - 6, fechar.bottom - 5), 2)
    pygame.draw.line(screen, (0, 0, 0), (fechar.right - 6, fechar.y + 3), (fechar.x + 4, fechar.bottom - 5), 2)
def botaoWin(rect, texto, foco):
    relevo(rect)
    img = fonteWin.render(texto, False, (0, 0, 0))
    screen.blit(img, img.get_rect(center=rect.center))
    if foco:
        pygame.draw.rect(screen, (0, 0, 0), rect, 1)
        for k in range(rect.x + 4, rect.right - 4, 2):
            screen.set_at((k, rect.y + 4), (0, 0, 0))
            screen.set_at((k, rect.bottom - 5), (0, 0, 0))
        for k in range(rect.y + 4, rect.bottom - 4, 2):
            screen.set_at((rect.x + 4, k), (0, 0, 0))
            screen.set_at((rect.right - 5, k), (0, 0, 0))
####################################################################################################
#Menu principal --> estado do jogo, janela e botoes do menu
estado = "menu"
jogoIniciado = False
focoMenu = 0
janelaMenu = pygame.Rect(0, 0, 380, 330)
janelaMenu.center = (screen.get_width() // 2, screen.get_height() // 2 - 20)
botoesMenu = [pygame.Rect(janelaMenu.centerx - 60, janelaMenu.y + 196 + 38 * k, 120, 30) for k in range(3)]
icones = [(pygame.transform.scale_by(tileset.subsurface(corte(5)), 0.75), "Meus Documentos"), (framesEsq[0], "Ctrl+Z.exe")]
#Dialogos, derrota e vitoria --> janelas e variaveis das telas de pausa
iconeErro = tileset.subsurface(corte(6))
dialogos = []
gatilhosDisparados = set()
dialogoTempo = 0
fundoPausa = None
perdeu = False
venceu = False
vitoriaTempo = 0
tempoInicioFase = 0
resultadoFase = (0, 0, 0)
janelaVitoria = pygame.Rect(0, 0, 460, 270)
janelaVitoria.center = (screen.get_width() // 2, screen.get_height() // 2)
botoesVitoria = [pygame.Rect(janelaVitoria.centerx - 140 + 150 * k, janelaVitoria.bottom - 44, 130, 30) for k in range(2)]
focoDerrota = 0
janelaDerrota = pygame.Rect(0, 0, 440, 170)
janelaDerrota.center = (screen.get_width() // 2, screen.get_height() // 2)
botoesDerrota = [pygame.Rect(janelaDerrota.centerx - 140 + 150 * k, janelaDerrota.bottom - 44, 130, 30) for k in range(2)]
janelaDialogo = pygame.Rect(0, 0, 620, 150)
janelaDialogo.midtop = (screen.get_width() // 2, 74)
botaoOk = pygame.Rect(janelaDialogo.right - 92, janelaDialogo.bottom - 40, 80, 28)
#Quebra o texto em linhas q cabem na largura da janela
def quebrarTexto(texto, fonteTexto, largura):
    linhas = []
    for paragrafo in texto.split("\n"):
        linha = ""
        for palavra in paragrafo.split(" "):
            teste = palavra if not linha else linha + " " + palavra
            if fonteTexto.size(teste)[0] <= largura:
                linha = teste
            else:
                linhas.append(linha)
                linha = palavra
        linhas.append(linha)
    return linhas
#Luta final --> Defrag joga blocos nos arquivos dela, jogador e copias bloqueiam
corteArquivo, corteBlocoDefrag = corte(16), corte(17)
bloqueiosFinalA = 15
tempoDeixarIr = 6000
velocidadeBloco = 0.3
finalEscolhido = None
fimTempo = 0
def reiniciarLuta():
    global arquivos, blocos, bloqueados, lutaAtiva, avisoDeixar, paradoTempo, proximoBloco, finalEscolhido
    arquivos = arquivosBase[:]
    blocos = []
    bloqueados = 0
    lutaAtiva = False
    avisoDeixar = False
    paradoTempo = 0
    proximoBloco = 1500
    finalEscolhido = None
reiniciarLuta()
#Volta a fase pro comeco (vida, vidas, inimigos, checkpoint...)
def reiniciarFase():
    global posX, posY, velY, vida, vidas, checkpointX, checkpointY, checkpointAtivo, gravacao, copias, usosCtrlz, invencivel, empurraoTime, flashTime, avisoTime, olhandoDireita, tempoInicioFase, inimigos
    tempoInicioFase = tempoJogo
    inimigos = [[xInimigo, yInimigo, -1] for xInimigo, yInimigo in inimigosBase]
    posX, posY, velY = inicioX, inicioY, 0
    checkpointX, checkpointY = inicioX, inicioY
    checkpointAtivo = None
    vida, vidas = vidaMax, vidasMax
    gravacao, copias = [], []
    usosCtrlz = limiteCtrlz
    invencivel, empurraoTime, flashTime, avisoTime = 0, 0, 0, 0
    olhandoDireita = True
    reiniciarLuta()
#Inimigos, Eco e cenas
cortesBorracha = [corte(14), corte(15)]
imagemEco = framesCopia[0].copy()
imagemEco.set_alpha(140)
cenaI = 0
cenaTempo = 0
cenaAtual = []
cenaDepois = "jogo"
#Retratos dos personagens --> desenhos q aparecem nas cenas (Cursor, Eco, Sistema, Defrag)
retratos = {"Cursor": pygame.transform.scale_by(framesDir[0], 2)}
retrato = pygame.transform.scale_by(framesCopia[4], 2)
retrato.set_alpha(150)
retratos["Eco"] = retrato
retrato = pygame.Surface((96, 96), pygame.SRCALPHA)
pygame.draw.circle(retrato, (0, 0, 0), (48, 48), 40)
pygame.draw.circle(retrato, (255, 255, 255), (48, 48), 38)
pygame.draw.circle(retrato, (0, 0, 160), (48, 48), 34)
letraI = fonteTitulo.render("i", False, (255, 255, 255))
retrato.blit(letraI, letraI.get_rect(center=(48, 50)))
retratos["Sistema"] = retrato
retrato = pygame.Surface((96, 96), pygame.SRCALPHA)
coresDefrag = [(0, 0, 170), (0, 170, 170), (255, 255, 255), (0, 0, 170), (120, 120, 120)]
for linhaGrade in range(8):
    for colunaGrade in range(8):
        corBloco = coresDefrag[(linhaGrade * 5 + colunaGrade * 3) % len(coresDefrag)]
        if (linhaGrade, colunaGrade) in ((3, 2), (3, 5)):
            corBloco = (220, 0, 0)
        pygame.draw.rect(retrato, corBloco, (colunaGrade * 12, linhaGrade * 12, 11, 11))
retratos["Defrag"] = retrato
#Arquivos reais --> as memorias dela viram .txt de verdade em G3/C/Meus Documentos (so mexe nessa pasta)
pastaMemorias = os.path.join("C", "Meus Documentos")
ctrlzTotal = 0
def corromper(texto, nivel, semente):
    gerador = random.Random(semente)
    posicoes = [k for k in range(len(texto)) if texto[k] not in "\n "]
    gerador.shuffle(posicoes)
    letras = list(texto)
    for k in posicoes[:int(len(posicoes) * nivel)]:
        letras[k] = gerador.choice("░▒▓")
    return "".join(letras)
#Cada fase e cada Ctrl+Z usado estraga um pouco mais os arquivos
def nivelCorrupcao():
    return min(0.7, 0.05 * faseAtual + 0.01 * ctrlzTotal)
def escreverMemorias(novas, nivel):
    os.makedirs(pastaMemorias, exist_ok=True)
    for nome in os.listdir("fases/memorias"):
        destino = os.path.join(pastaMemorias, nome)
        if nome in novas or os.path.exists(destino):
            with open("fases/memorias/" + nome, encoding="utf-8") as arquivo:
                texto = arquivo.read()
            with open(destino, "w", encoding="utf-8") as arquivo:
                arquivo.write(corromper(texto, nivel, nome))
#Final B --> o Defrag apaga as memorias e deixa so o log dele
def apagarMemorias():
    os.makedirs(pastaMemorias, exist_ok=True)
    for nome in os.listdir("fases/memorias"):
        destino = os.path.join(pastaMemorias, nome)
        if os.path.exists(destino):
            os.remove(destino)
    with open(os.path.join(pastaMemorias, "log_defrag.txt"), "w", encoding="utf-8") as arquivo:
        arquivo.write(f"Desfragmentação concluída.\n\nArquivos corrompidos removidos: {len(os.listdir('fases/memorias'))}\nVezes que o cursor desfez: {ctrlzTotal}\n\nO computador está pronto para um novo usuário.\nObrigado, cursor.\n")
#Save --> guarda no save.txt a fase e o ultimo disquete (checkpoint) pego
faseSalva, checkpointSalvo = 0, -1
salvoTime = 0
iconeSalvo = pygame.transform.scale_by(tileset.subsurface(corte(13)), 0.5)
if os.path.exists("save.txt"):
    with open("save.txt", encoding="utf-8") as arquivo:
        for linha in arquivo:
            if linha.startswith("fase="):
                faseSalva = int(linha.split("=")[1])
            elif linha.startswith("checkpoint="):
                checkpointSalvo = int(linha.split("=")[1])
            elif linha.startswith("ctrlz="):
                ctrlzTotal = int(linha.split("=")[1])
def salvarJogo(indiceCheckpoint):
    global faseSalva, checkpointSalvo, salvoTime
    faseSalva, checkpointSalvo = faseAtual, indiceCheckpoint
    salvoTime = 1500
    with open("save.txt", "w", encoding="utf-8") as arquivo:
        arquivo.write(f"fase={faseSalva}\ncheckpoint={checkpointSalvo}\nctrlz={ctrlzTotal}\n")
def apagarSave():
    global faseSalva, checkpointSalvo
    faseSalva, checkpointSalvo = 0, -1
    if os.path.exists("save.txt"):
        os.remove("save.txt")
#Carrega o save --> abre a fase salva e, se tiver disquete, ja comeca nele (sem repetir cena e dialogos)
def carregarJogo():
    global faseAtual, estado, dialogos, gatilhosDisparados, checkpointAtivo, checkpointX, checkpointY, posX, posY, salvoTime
    faseAtual, indice = faseSalva, checkpointSalvo
    carregarFase(listaFases[faseAtual])
    comecarFase()
    salvarJogo(indice)
    salvoTime = 0
    if 0 <= indice < len(checkpoints):
        checkpointAtivo = checkpoints[indice]
        checkpointX = checkpointAtivo.x + (tileSize - larguraJogador) / 2
        checkpointY = checkpointAtivo.bottom - alturaJogador
        posX, posY = checkpointX, checkpointY
        gatilhosDisparados = {k for k in range(len(gatilhosFase)) if gatilhosFase[k][0] <= checkpointAtivo.centerx}
        estado = "jogo"
        dialogos = []
#Comeca a fase --> se tiver cena antes mostra ela, senao vai direto pro jogo
def comecarFase():
    global estado, dialogos, dialogoTempo, gatilhosDisparados, cenaI, cenaTempo, cenaAtual, cenaDepois
    reiniciarFase()
    salvarJogo(-1)
    gatilhosDisparados = set()
    dialogoTempo = 0
    cenaI, cenaTempo = 0, 0
    cenaAtual, cenaDepois = cenaFase, "jogo"
    if cenaFase:
        estado = "cena"
        dialogos = []
    else:
        estado = "jogo"
        dialogos = dialogosFase[:]
####################################################################################################
#Loop principal --> cada estado (menu, historia, cena...) eh uma tela diferente
while True:
    #Tela do menu
    if estado == "menu":
        opcoes = (["Continuar"] if jogoIniciado else []) + ["Novo jogo"] + (["Carregar jogo"] if os.path.exists("save.txt") and not jogoIniciado else []) + ["Sair"]
        focoMenu = min(focoMenu, len(opcoes) - 1)
        escolha = None
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_DOWN, pygame.K_TAB):
                    focoMenu = (focoMenu + 1) % len(opcoes)
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    escolha = focoMenu
                if event.key == pygame.K_ESCAPE and jogoIniciado:
                    escolha = 0
            if event.type == MOUSEMOTION:
                for k in range(len(opcoes)):
                    if botoesMenu[k].collidepoint(event.pos):
                        focoMenu = k
            if event.type == MOUSEBUTTONDOWN and event.button == 1:
                for k in range(len(opcoes)):
                    if botoesMenu[k].collidepoint(event.pos):
                        escolha = k
                if pygame.Rect(16, 20, 100, 70).collidepoint(event.pos) and hasattr(os, "startfile"):
                    os.makedirs(pastaMemorias, exist_ok=True)
                    os.startfile(os.path.abspath(pastaMemorias))
        opcaoEscolhida = opcoes[escolha] if escolha is not None else None
        if opcaoEscolhida == "Continuar":
            estado = "jogo"
        elif opcaoEscolhida == "Novo jogo":
            faseAtual = 0
            carregarFase(listaFases[faseAtual])
            comecarFase()
            if historia:
                estado = "historia"
                historiaI, historiaTempo = 0, 0
                dialogos = []
            jogoIniciado = True
        elif opcaoEscolhida == "Carregar jogo":
            carregarJogo()
            jogoIniciado = True
        elif opcaoEscolhida == "Sair":
            pygame.quit()
            sys.exit()
        screen.fill(corDesktop)
        for k in range(len(icones)):
            img, nome = icones[k]
            centroX = 66
            topo = 24 + 90 * k
            screen.blit(img, img.get_rect(midtop=(centroX, topo)))
            legenda = fonteWin.render(nome, False, (255, 255, 255))
            screen.blit(legenda, legenda.get_rect(midtop=(centroX, topo + 46)))
        janela(janelaMenu, "Ctrl+Z")
        titulo = fonteTitulo.render("Ctrl+Z", False, (0, 0, 128))
        screen.blit(titulo, titulo.get_rect(center=(janelaMenu.centerx + 20, janelaMenu.y + 70)))
        screen.blit(framesDir[0], (janelaMenu.centerx - titulo.get_width() // 2 - 40, janelaMenu.y + 46))
        for k, frase in enumerate(["Um computador esquecido.", "Um cursor que ainda espera.", "Algumas coisas não deveriam ser desfeitas."]):
            linha = fonteWin.render(frase, False, (0, 0, 0))
            screen.blit(linha, linha.get_rect(center=(janelaMenu.centerx, janelaMenu.y + 112 + 20 * k)))
        pygame.draw.line(screen, (128, 128, 128), (janelaMenu.x + 12, janelaMenu.y + 180), (janelaMenu.right - 13, janelaMenu.y + 180))
        pygame.draw.line(screen, (255, 255, 255), (janelaMenu.x + 12, janelaMenu.y + 181), (janelaMenu.right - 13, janelaMenu.y + 181))
        for k in range(len(opcoes)):
            botaoWin(botoesMenu[k], opcoes[k], focoMenu == k)
        barraTarefas = pygame.Rect(0, screen.get_height() - 30, screen.get_width(), 30)
        relevo(barraTarefas)
        iniciar = pygame.Rect(4, barraTarefas.y + 4, 70, 22)
        relevo(iniciar)
        screen.blit(fonteWinBold.render("Iniciar", False, (0, 0, 0)), (iniciar.x + 12, iniciar.y + 3))
        relogio = pygame.Rect(barraTarefas.right - 70, barraTarefas.y + 4, 66, 22)
        relevo(relogio, True)
        hora = fonteWin.render(time.strftime("%H:%M"), False, (0, 0, 0))
        screen.blit(hora, hora.get_rect(center=relogio.center))
        pygame.display.update()
        clock.tick(60)
        continue

    #Tela da historia de abertura (estilo DOS)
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
        historiaTempo = historiaTempo + clock.tick(60)
        linhasHistoria = quebrarTexto(historia[historiaI], fonteDos, 620)
        totalLetras = sum(len(l) for l in linhasHistoria)
        letras = min(totalLetras, int(historiaTempo / 35))
        if avancar and letras < totalLetras:
            historiaTempo = totalLetras * 35
            letras = totalLetras
        elif avancar or pular:
            historiaI = historiaI + 1
            historiaTempo = 0
            if pular or historiaI >= len(historia):
                estado = "cena" if cenaFase else "jogo"
                dialogos = [] if cenaFase else dialogosFase[:]
                dialogoTempo = 0
            continue
        screen.fill((0, 0, 0))
        topoHistoria = screen.get_height() // 2 - 14 * len(linhasHistoria)
        restantes = letras
        fimX, fimY = 90, topoHistoria
        for k, linhaTexto in enumerate(linhasHistoria):
            parte = linhaTexto[:max(0, restantes)]
            if restantes > 0 or k == 0:
                imagemLinha = fonteDos.render(parte, True, (192, 192, 192))
                screen.blit(imagemLinha, (90, topoHistoria + 28 * k))
                fimX, fimY = 90 + imagemLinha.get_width(), topoHistoria + 28 * k
            restantes = restantes - len(linhaTexto)
        if (historiaTempo // 400) % 2 == 0:
            screen.blit(fonteDos.render("_", True, (192, 192, 192)), (fimX + 2, fimY))
        screen.blit(fonteHud.render(f"{historiaI + 1}/{len(historia)}", True, (90, 90, 90)), (screen.get_width() - 60, 20))
        screen.blit(fonteHud.render("ENTER continuar     ESC pular", True, (90, 90, 90)), (90, screen.get_height() - 50))
        pygame.display.update()
        continue

    #Tela de cena --> personagens conversando, Defrag em vermelho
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
        cenaTempo = cenaTempo + clock.tick(60)
        personagem, fala = cenaAtual[cenaI]
        vilao = personagem == "Defrag"
        caixaFala = pygame.Rect(50, 400, 700, 150)
        linhasFala = quebrarTexto(fala, fonteWin, caixaFala.width - 40)
        totalLetras = sum(len(l) for l in linhasFala)
        letras = min(totalLetras, int(cenaTempo / 30))
        if avancar and letras < totalLetras:
            cenaTempo = totalLetras * 30
            letras = totalLetras
        elif avancar or pular:
            cenaI = cenaI + 1
            cenaTempo = 0
            if pular or cenaI >= len(cenaAtual):
                estado = cenaDepois
                if cenaDepois == "jogo":
                    dialogos = dialogosFase[:]
                    dialogoTempo = 0
                else:
                    vitoriaTempo = 0
                    focoDerrota = 0
            continue
        screen.fill((0, 40, 40))
        caixaRetrato = pygame.Rect(50 if personagem == "Cursor" else 590, 200, 160, 180)
        janela(caixaRetrato, personagem, vilao)
        imagemRetrato = retratos.get(personagem, retratos["Sistema"])
        screen.blit(imagemRetrato, imagemRetrato.get_rect(center=(caixaRetrato.centerx, caixaRetrato.centery + 10)))
        janela(caixaFala, personagem, vilao)
        restantes = letras
        for k, linhaTexto in enumerate(linhasFala):
            parte = linhaTexto[:max(0, restantes)]
            restantes = restantes - len(linhaTexto)
            screen.blit(fonteWin.render(parte, False, (180, 0, 0) if vilao else (0, 0, 0)), (caixaFala.x + 20, caixaFala.y + 38 + 20 * k))
        screen.blit(fonteHud.render(f"{cenaI + 1}/{len(cenaAtual)}", True, (120, 160, 160)), (screen.get_width() - 60, 20))
        screen.blit(fonteHud.render("ENTER continuar     ESC pular", True, (120, 160, 160)), (50, screen.get_height() - 36))
        pygame.display.update()
        continue

    #Tela de dialogo --> caixinha do windows por cima do jogo pausado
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
        dialogoTempo = dialogoTempo + clock.tick(60)
        tituloDialogo, textoDialogo = dialogos[0]
        linhasDialogo = quebrarTexto(textoDialogo, fonteWin, janelaDialogo.width - 90)
        totalLetras = sum(len(l) for l in linhasDialogo)
        letras = min(totalLetras, int(dialogoTempo / 25))
        if avancar and letras < totalLetras:
            dialogoTempo = totalLetras * 25
            letras = totalLetras
        elif avancar:
            dialogos.pop(0)
            dialogoTempo = 0
            if not dialogos:
                estado = "jogo"
                continue
            tituloDialogo, textoDialogo = dialogos[0]
            linhasDialogo = quebrarTexto(textoDialogo, fonteWin, janelaDialogo.width - 90)
            letras = 0
        screen.blit(fundoPausa, (0, 0))
        janela(janelaDialogo, tituloDialogo, tituloDialogo == "Defrag")
        centroIcone = (janelaDialogo.x + 36, janelaDialogo.y + 58)
        pygame.draw.circle(screen, (0, 0, 0), centroIcone, 17)
        pygame.draw.circle(screen, (255, 255, 255), centroIcone, 16)
        pygame.draw.circle(screen, (0, 0, 160), centroIcone, 14)
        letraI = fonteWinBold.render("i", False, (255, 255, 255))
        screen.blit(letraI, letraI.get_rect(center=centroIcone))
        restantes = letras
        for k, linhaTexto in enumerate(linhasDialogo):
            parte = linhaTexto[:max(0, restantes)]
            restantes = restantes - len(linhaTexto)
            screen.blit(fonteWin.render(parte, False, (180, 0, 0) if tituloDialogo == "Defrag" else (0, 0, 0)), (janelaDialogo.x + 66, janelaDialogo.y + 36 + 20 * k))
        if letras >= sum(len(l) for l in linhasDialogo):
            botaoWin(botaoOk, "OK", True)
        pygame.display.update()
        continue

    #Tela de derrota
    if estado == "derrota":
        escolha = None
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == KEYDOWN:
                if event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_TAB):
                    focoDerrota = 1 - focoDerrota
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    escolha = focoDerrota
            if event.type == MOUSEMOTION:
                for k in range(2):
                    if botoesDerrota[k].collidepoint(event.pos):
                        focoDerrota = k
            if event.type == MOUSEBUTTONDOWN and event.button == 1:
                for k in range(2):
                    if botoesDerrota[k].collidepoint(event.pos):
                        escolha = k
        if escolha is not None:
            reiniciarFase()
            if escolha == 0:
                estado = "jogo"
            else:
                estado = "menu"
                jogoIniciado = False
                focoMenu = 0
            continue
        screen.blit(fundoPausa, (0, 0))
        janela(janelaDerrota, "Ctrl+Z.exe")
        screen.blit(iconeErro, (janelaDerrota.x + 18, janelaDerrota.y + 38))
        for k, frase in enumerate(["Ctrl+Z.exe executou uma operação ilegal", "e será finalizado.", "", "Vidas restantes: 0"]):
            screen.blit(fonteWin.render(frase, False, (0, 0, 0)), (janelaDerrota.x + 80, janelaDerrota.y + 40 + 18 * k))
        for k, textoBotao in enumerate(["Tentar de novo", "Menu principal"]):
            botaoWin(botoesDerrota[k], textoBotao, focoDerrota == k)
        pygame.display.update()
        clock.tick(60)
        continue

    #Tela de vitoria --> animacao de copiando e resultado da fase
    if estado == "vitoria":
        escolha = None
        vitoriaTempo = vitoriaTempo + clock.tick(60)
        proxima = faseAtual + 1 < len(listaFases)
        progresso = min(1, vitoriaTempo / 1500)
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if event.type == KEYDOWN:
                if progresso < 1 and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    vitoriaTempo = 1500
                elif event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_TAB):
                    focoDerrota = 1 - focoDerrota
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    escolha = focoDerrota
            if progresso >= 1 and event.type == MOUSEMOTION:
                for k in range(2):
                    if botoesVitoria[k].collidepoint(event.pos):
                        focoDerrota = k
            if progresso >= 1 and event.type == MOUSEBUTTONDOWN and event.button == 1:
                for k in range(2):
                    if botoesVitoria[k].collidepoint(event.pos):
                        escolha = k
        if escolha is not None:
            if proxima:
                faseAtual = faseAtual + 1
                carregarFase(listaFases[faseAtual])
            if escolha == 0:
                comecarFase()
            else:
                reiniciarFase()
                estado = "menu"
                jogoIniciado = False
                focoMenu = 0
            continue
        screen.blit(fundoPausa, (0, 0))
        janela(janelaVitoria, "Copiando...")
        pasta = tileset.subsurface(corte(5))
        screen.blit(pasta, (janelaVitoria.x + 40, janelaVitoria.y + 34))
        screen.blit(pasta, (janelaVitoria.right - 88, janelaVitoria.y + 34))
        if progresso < 1:
            papelX = janelaVitoria.x + 90 + (janelaVitoria.width - 228) * ((vitoriaTempo % 500) / 500)
            pygame.draw.rect(screen, (255, 255, 255), (papelX, janelaVitoria.y + 46, 14, 18))
            pygame.draw.rect(screen, (0, 0, 0), (papelX, janelaVitoria.y + 46, 14, 18), 1)
        screen.blit(fonteWin.render("Salvando memória em C:\\Meus Documentos...", False, (0, 0, 0)), (janelaVitoria.x + 20, janelaVitoria.y + 92))
        barraCopia = pygame.Rect(janelaVitoria.x + 20, janelaVitoria.y + 114, janelaVitoria.width - 40, 20)
        relevo(barraCopia, True)
        for k in range(int(progresso * ((barraCopia.width - 6) // 14))):
            pygame.draw.rect(screen, (0, 0, 128), (barraCopia.x + 3 + k * 14, barraCopia.y + 3, 12, barraCopia.height - 6))
        if progresso >= 1:
            segundos, usados, restantes = resultadoFase
            screen.blit(fonteWinBold.render("Fase concluída!", False, (0, 0, 128)), (janelaVitoria.x + 20, janelaVitoria.y + 146))
            for k, frase in enumerate([f"Tempo: {segundos:.1f} s".replace(".", ","), f"CTRL+Z usados: {usados} de {limiteCtrlz}", f"Vidas restantes: {restantes}"]):
                screen.blit(fonteWin.render(frase, False, (0, 0, 0)), (janelaVitoria.x + 20, janelaVitoria.y + 168 + 18 * k))
            for k, textoBotao in enumerate(["Próxima fase" if proxima else "Jogar de novo", "Menu principal"]):
                botaoWin(botoesVitoria[k], textoBotao, focoDerrota == k)
        pygame.display.update()
        continue

    #Tela do fim --> final A (tela azul, o pc nao aguenta) ou final B (pc reinicia com outra pessoa)
    if estado == "fim":
        fimTempo = fimTempo + clock.tick(60)
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            if fimTempo > 2500 and (event.type == KEYDOWN or (event.type == MOUSEBUTTONDOWN and event.button == 1)):
                apagarSave()
                faseAtual = 0
                carregarFase(listaFases[faseAtual])
                reiniciarFase()
                estado = "menu"
                jogoIniciado = False
                focoMenu = 0
        if finalEscolhido == "A":
            screen.fill((0, 0, 170))
            tituloErro = fonteDos.render(" Windows ", True, (0, 0, 170), (192, 192, 192))
            screen.blit(tituloErro, tituloErro.get_rect(midtop=(screen.get_width() // 2, 130)))
            frasesErro = ["Ocorreu um erro fatal 0E em 0028:C0011E36.", "Os arquivos restaurados danificaram o disco.", "", "O sistema não pode continuar.", "", "Tudo dela ainda está aqui.", "Nada mais funciona."]
            for k, frase in enumerate(frasesErro):
                screen.blit(fonteDos.render(frase, True, (255, 255, 255)), (110, 190 + 28 * k))
            if fimTempo > 2500 and (fimTempo // 500) % 2 == 0:
                screen.blit(fonteDos.render("Pressione qualquer tecla para desfazer _", True, (255, 255, 255)), (110, 450))
        else:
            screen.fill(corDesktop)
            janelaBemVindo = pygame.Rect(0, 0, 440, 190)
            janelaBemVindo.center = (screen.get_width() // 2, 220)
            janela(janelaBemVindo, "Bem-vindo")
            for k, frase in enumerate(["Bem-vindo ao Windows 95.", "", "Novo usuário: Ana", "Este computador era da sua avó.", "Cuide bem dele."]):
                screen.blit((fonteWinBold if k == 0 else fonteWin).render(frase, False, (0, 0, 0)), (janelaBemVindo.x + 24, janelaBemVindo.y + 40 + 22 * k))
            maoX = screen.get_width() // 2 + 220 * math.sin(fimTempo / 1300)
            maoY = 430 + 50 * math.sin(fimTempo / 700)
            screen.blit(framesDir[0], (maoX, maoY))
            if fimTempo > 2500:
                textoFim = fonteTitulo.render("FIM", False, (255, 255, 255))
                screen.blit(textoFim, textoFim.get_rect(center=(screen.get_width() // 2, 530)))
        pygame.display.update()
        continue
    ################################################################################################
    #Jogo --> eventos (pulo, ESC, F1 e Ctrl+Z)
    perdeu = False
    venceu = False
    for event in pygame.event.get():
        if event.type == QUIT:
            pygame.quit()
            sys.exit()
        if event.type == KEYDOWN:
            paradoTempo = 0
            if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w) and noChao:
                velY = -forcaPulo
            if event.key == pygame.K_F1:
                mostrarColliders = not mostrarColliders
            if event.key == pygame.K_ESCAPE:
                estado = "menu"
                focoMenu = 0
            if event.key == pygame.K_z and event.mod & pygame.KMOD_CTRL and gravacao and usosCtrlz == 0:
                avisoTime = 1500
            elif event.key == pygame.K_z and event.mod & pygame.KMOD_CTRL and gravacao:
                usosCtrlz = usosCtrlz - 1
                ctrlzTotal = ctrlzTotal + 1
                ultimaGravacao = gravacao[:]
                _, posX, posY, velY, olhandoDireita, _ = gravacao[0]
                gravacao = [gravacao[0]]
                flashTime = 150
                _, copiaX, copiaY, copiaVelY, copiaDir, copiaFrame = ultimaGravacao[0]
                copias.append({"gravacao": ultimaGravacao, "inicio": tempoJogo, "i": 0, "terminou": False, "x": copiaX, "y": copiaY, "velY": copiaVelY, "dir": copiaDir, "frame": copiaFrame})
                if len(copias) > maxCopias:
                    copias.pop(0)
    #Tempo do frame
    clock.tick(60)
    dt = min(clock.get_time(), 50)
    tempoJogo = tempoJogo + dt
    #Botoes apertados abrem as portas (firewall) do mesmo canal
    corpos = [pygame.Rect(posX, posY, larguraJogador, alturaJogador)]
    for copia in copias:
        corpos.append(pygame.Rect(copia["x"], copia["y"], larguraJogador, alturaJogador))
    canaisAtivos = set()
    botoesApertados = []
    for botao, canal in botoes:
        for corpo in corpos:
            if botao.colliderect(corpo):
                canaisAtivos.add(canal)
                botoesApertados.append(botao)
    solidosFrame = colliders[:]
    for porta, canal in portas:
        ocupada = False
        for corpo in corpos:
            if porta.colliderect(corpo):
                ocupada = True
        if canal not in canaisAtivos and not ocupada:
            solidosFrame.append(porta)
    #Movimento e colisao do jogador
    keys = pygame.key.get_pressed()
    andando = False
    oldPosX = posX
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        posX = posX + velocidade * dt
        olhandoDireita = True
        andando = True
    elif keys[pygame.K_LEFT] or keys[pygame.K_a]:
        posX = posX - velocidade * dt
        olhandoDireita = False
        andando = True
    if empurraoTime > 0:
        posX = posX + velX * dt
        empurraoTime = empurraoTime - dt
    posX = max(0, min(posX, larguraMapa - larguraJogador))
    colliderJogador = pygame.Rect(posX, posY, larguraJogador, alturaJogador)
    for collider in solidosFrame:
        if colliderJogador.colliderect(collider):
            if posX > oldPosX:
                posX = collider.left - larguraJogador
            else:
                posX = collider.right
            colliderJogador.x = posX
    velY = min(velY + gravidade * dt, velMaxQueda)
    posY = posY + velY * dt
    colliderJogador = pygame.Rect(posX, posY, larguraJogador, alturaJogador)
    for collider in solidosFrame:
        if colliderJogador.colliderect(collider):
            if velY > 0:
                posY = collider.top - alturaJogador
            else:
                posY = collider.bottom
            velY = 0
            colliderJogador.y = posY
    pe = colliderJogador.move(0, 1)
    noChao = False
    for collider in solidosFrame:
        if pe.colliderect(collider):
            noChao = True
    #Inimigos andam e viram qnd batem na parede ou chegam na beirada
    for inimigo in inimigos:
        xNovo = inimigo[0] + inimigo[2] * velocidadeInimigo * dt
        corpoInimigo = pygame.Rect(xNovo, inimigo[1], larguraInimigo, alturaInimigo)
        frenteX = corpoInimigo.right if inimigo[2] > 0 else corpoInimigo.left - 2
        chaoFrente = pygame.Rect(frenteX, corpoInimigo.bottom, 2, 2)
        bateu = False
        for collider in solidosFrame:
            if corpoInimigo.colliderect(collider):
                bateu = True
        temChao = False
        for collider in solidosFrame:
            if chaoFrente.colliderect(collider):
                temChao = True
        if bateu or not temChao:
            inimigo[2] = -inimigo[2]
        else:
            inimigo[0] = xNovo
    #Checkpoint, saida e gatilhos de dialogo
    for checkpoint in checkpoints:
        if colliderJogador.colliderect(checkpoint) and checkpointAtivo != checkpoint:
            checkpointAtivo = checkpoint
            salvarJogo(checkpoints.index(checkpoint))
            checkpointX = checkpoint.x + (tileSize - larguraJogador) / 2
            checkpointY = checkpoint.bottom - alturaJogador
    for saida in saidas:
        if colliderJogador.colliderect(saida):
            venceu = True
    for k in range(len(gatilhosFase)):
        xGatilho, tituloGatilho, textoGatilho = gatilhosFase[k]
        if k not in gatilhosDisparados and colliderJogador.centerx >= xGatilho:
            gatilhosDisparados.add(k)
            dialogos.append((tituloGatilho, textoGatilho))
    #Luta final --> blocos caem nos arquivos, quem bloqueia eh o jogador ou uma copia (q some)
    if colunaArena is not None and colliderJogador.centerx >= colunaArena * tileSize:
        lutaAtiva = True
    if lutaAtiva:
        paradoTempo = 0 if andando else paradoTempo + dt
        proximoBloco = proximoBloco - dt
        if proximoBloco <= 0 and arquivos:
            alvo = random.choice(arquivos)
            blocos.append([alvo.x, -tileSize])
            proximoBloco = max(700, 1500 - 50 * bloqueados)
        for bloco in blocos[:]:
            bloco[1] = bloco[1] + velocidadeBloco * dt
            corpoBloco = pygame.Rect(bloco[0], bloco[1], tileSize, tileSize)
            copiasAtingidas = [copia for copia in copias if corpoBloco.colliderect(pygame.Rect(copia["x"], copia["y"], larguraJogador, alturaJogador))]
            arquivosAtingidos = [arquivo for arquivo in arquivos if corpoBloco.colliderect(arquivo)]
            if copiasAtingidas or corpoBloco.colliderect(colliderJogador):
                bloqueados = bloqueados + 1
                paradoTempo = 0
                if copiasAtingidas:
                    copias.remove(copiasAtingidas[0])
                blocos.remove(bloco)
            elif arquivosAtingidos:
                arquivos.remove(arquivosAtingidos[0])
                blocos.remove(bloco)
            elif bloco[1] > alturaMapa:
                blocos.remove(bloco)
        if bloqueados >= bloqueiosFinalA // 2 and not avisoDeixar:
            avisoDeixar = True
            dialogos.append(("Defrag", "Ela não volta. Deixe-a ir."))
        if bloqueados >= bloqueiosFinalA:
            finalEscolhido = "A"
        elif not arquivos or paradoTempo >= tempoDeixarIr:
            finalEscolhido = "B"
    #Dano --> firewall, erro e inimigo tiram 1 de vida e empurram
    if invencivel > 0:
        invencivel = invencivel - dt
    else:
        perigos = [porta for porta, canal in portas if porta in solidosFrame] + erros + [pygame.Rect(xInimigo, yInimigo, larguraInimigo, alturaInimigo) for xInimigo, yInimigo, _ in inimigos]
        for perigo in perigos:
            if colliderJogador.inflate(6, 0).colliderect(perigo):
                vida = vida - 1
                invencivel = 1000
                velX = -0.45 if perigo.centerx > colliderJogador.centerx else 0.45
                empurraoTime = 180
                velY = -0.5
                break
    #Morte --> perde uma vida e volta pro checkpoint
    if posY > alturaMapa or vida <= 0:
        vidas = vidas - 1
        if vidas <= 0:
            perdeu = True
        posX, posY, velY = checkpointX, checkpointY, 0
        vida = vidaMax
        invencivel = 1000
        empurraoTime = 0
        gravacao = []
        copias = []
        usosCtrlz = limiteCtrlz
        inimigos = [[xInimigo, yInimigo, -1] for xInimigo, yInimigo in inimigosBase]
    #Animacao do cursor
    if not noChao:
        frameAtual = framePulo
    elif andando:
        animTime = animTime + dt
        if animTime / 1000 > 0.1:
            iCiclo = (iCiclo + 1) % len(cicloAndar)
            animTime = 0
        frameAtual = cicloAndar[iCiclo]
    else:
        iCiclo = 0
        frameAtual = 0
    #Grava os ultimos 2s pro Ctrl+Z
    gravacao.append((tempoJogo, posX, posY, velY, olhandoDireita, frameAtual))
    while gravacao[0][0] < tempoJogo - tempoRewind:
        gravacao.pop(0)
    #Cada copia repete a sua gravacao e dps fica parada com gravidade
    for copia in copias[:]:
        if not copia["terminou"]:
            tempoCopia = copia["gravacao"][0][0] + tempoJogo - copia["inicio"]
            while copia["i"] < len(copia["gravacao"]) - 1 and copia["gravacao"][copia["i"] + 1][0] <= tempoCopia:
                copia["i"] = copia["i"] + 1
            _, copia["x"], copia["y"], copia["velY"], copia["dir"], copia["frame"] = copia["gravacao"][copia["i"]]
            if copia["i"] == len(copia["gravacao"]) - 1:
                copia["terminou"] = True
        else:
            copia["frame"] = 0
            copia["velY"] = min(copia["velY"] + gravidade * dt, velMaxQueda)
            copia["y"] = copia["y"] + copia["velY"] * dt
            colliderCopia = pygame.Rect(copia["x"], copia["y"], larguraJogador, alturaJogador)
            for collider in solidosFrame:
                if colliderCopia.colliderect(collider):
                    if copia["velY"] > 0:
                        copia["y"] = collider.top - alturaJogador
                    else:
                        copia["y"] = collider.bottom
                    copia["velY"] = 0
                    colliderCopia.y = copia["y"]
            if copia["y"] > alturaMapa:
                copias.remove(copia)
    #Camera segue o jogador
    camX = posX + larguraJogador / 2 - screen.get_width() / 2
    camY = posY + alturaJogador / 2 - screen.get_height() / 2
    camX = max(0, min(camX, larguraMapa - screen.get_width()))
    if lutaAtiva:
        camX = larguraMapa - screen.get_width()
    camY = max(0, min(camY, alturaMapa - screen.get_height()))
    #Desenho do mapa, objetos e personagens
    screen.fill(corFundoFase)
    for i in range(len(mapa)):
        for j in range(len(mapa[i])):
            letra = mapa[i][j]
            if letra in cortes:
                screen.blit(tileset, (j * tileSize - camX, i * tileSize - camY), cortes[letra])
    for botao, canal in botoes:
        screen.blit(tileset, (botao.x - camX, botao.y - 10 * escala - camY), corteBotaoApertado if botao in botoesApertados else corteBotao)
    for porta, canal in portas:
        frameFogo = (int(tempoJogo // 150) + porta.y // tileSize) % 2
        screen.blit(tileset, (porta.x - camX, porta.y - camY), cortesFirewall[frameFogo] if porta in solidosFrame else cortePortaAberta)
    _, voltaX, voltaY, _, voltaDir, voltaFrame = gravacao[0]
    screen.blit(fantasma[voltaFrame + 4 * voltaDir], (voltaX - camX, voltaY - camY))
    for copia in copias:
        screen.blit(framesCopia[copia["frame"] + 4 * copia["dir"]], (copia["x"] - camX, copia["y"] - camY))
    for checkpoint in checkpoints:
        screen.blit(tileset, (checkpoint.x - camX, checkpoint.y - camY), cortesDisquete[checkpoint == checkpointAtivo])
    for xInimigo, yInimigo, direcao in inimigos:
        imagemInimigo = tileset.subsurface(cortesBorracha[int(tempoJogo // 200) % 2])
        if direcao > 0:
            imagemInimigo = pygame.transform.flip(imagemInimigo, True, False)
        screen.blit(imagemInimigo, (xInimigo - 3 - camX, yInimigo + alturaInimigo - tileSize - camY))
    for xEco, yEco in ecos:
        puloEco = abs(math.sin(tempoJogo / 350)) * 40
        screen.blit(imagemEco, (xEco - camX, yEco - puloEco - camY))
    for arquivo in arquivos:
        screen.blit(tileset, (arquivo.x - camX, arquivo.y - camY), corteArquivo)
    for xBloco, yBloco in blocos:
        pygame.draw.line(screen, (220, 0, 0), (xBloco + tileSize // 2 - camX, yBloco + tileSize - camY), (xBloco + tileSize // 2 - camX, alturaMapa - 2 * tileSize - camY), 1)
        screen.blit(tileset, (xBloco - camX, yBloco - camY), corteBlocoDefrag)
    if lutaAtiva:
        rostoDefrag = retratos["Defrag"]
        screen.blit(rostoDefrag, rostoDefrag.get_rect(midtop=(screen.get_width() // 2, 40 + 6 * math.sin(tempoJogo / 400))))
        caixaLuta = pygame.Rect(0, 0, 330, 26)
        caixaLuta.midtop = (screen.get_width() // 2, 146)
        relevo(caixaLuta)
        textoLuta = fonteHud.render(f"Bloqueios: {bloqueados}/{bloqueiosFinalA}      Arquivos dela: {len(arquivos)}", True, (0, 0, 0))
        screen.blit(textoLuta, textoLuta.get_rect(center=caixaLuta.center))
    frames = framesDir if olhandoDireita else framesEsq
    if invencivel <= 0 or int(tempoJogo // 100) % 2 == 0:
        screen.blit(frames[frameAtual], (posX - camX, posY - camY))
    if mostrarColliders:
        for collider in solidosFrame:
            pygame.draw.rect(screen, (0, 0, 255), collider.move(-camX, -camY), 2)
        pygame.draw.rect(screen, (255, 0, 0), colliderJogador.move(-camX, -camY), 2)
    #Flash branco do Ctrl+Z
    if flashTime > 0:
        flash = pygame.Surface(screen.get_size())
        flash.fill((255, 255, 255))
        flash.set_alpha(int(180 * flashTime / 150))
        screen.blit(flash, (0, 0))
        flashTime = flashTime - dt
    #HUD
    screen.blit(fonte.render("← → andar   ESPAÇO pular   CTRL+Z desfazer   ESC menu", True, (255, 255, 255)), (12, 8))
    textoHud = fonteHud.render(f"Memória de desfazer: {usosCtrlz}" + (f"    Cópias: {len(copias)}/{maxCopias}" if maxCopias > 1 else ""), True, (0, 0, 0))
    caixaHud = pygame.Rect(screen.get_width() - textoHud.get_width() - 30, 8, textoHud.get_width() + 20, 26)
    pygame.draw.rect(screen, (192, 192, 192), caixaHud)
    pygame.draw.lines(screen, (255, 255, 255), False, [caixaHud.bottomleft, caixaHud.topleft, caixaHud.topright])
    pygame.draw.lines(screen, (0, 0, 0), False, [caixaHud.topright, caixaHud.bottomright, caixaHud.bottomleft])
    screen.blit(textoHud, (caixaHud.x + 10, caixaHud.y + 4))
    caixaVida = pygame.Rect(caixaHud.x, caixaHud.bottom + 6, caixaHud.width, 26)
    relevo(caixaVida)
    screen.blit(fonteHud.render(f"Vida   x{vidas}", True, (0, 0, 0)), (caixaVida.x + 10, caixaVida.y + 4))
    barraVida = pygame.Rect(caixaVida.right - 96, caixaVida.y + 5, 86, 16)
    relevo(barraVida, True)
    larguraBloco = (barraVida.width - 4) // vidaMax
    for k in range(vida):
        pygame.draw.rect(screen, (0, 0, 128), (barraVida.x + 3 + k * larguraBloco, barraVida.y + 3, larguraBloco - 2, barraVida.height - 6))
    if salvoTime > 0:
        caixaSalvo = pygame.Rect(12, screen.get_height() - 44, 130, 30)
        relevo(caixaSalvo)
        screen.blit(iconeSalvo, (caixaSalvo.x + 8, caixaSalvo.y + 3))
        screen.blit(fonteWin.render("Jogo salvo", False, (0, 0, 0)), (caixaSalvo.x + 40, caixaSalvo.y + 7))
        salvoTime = salvoTime - dt
    if avisoTime > 0:
        textoAviso = fonteHud.render("Não é possível desfazer: memória insuficiente.", True, (255, 255, 255))
        caixaAviso = pygame.Rect(0, 0, textoAviso.get_width() + 30, 36)
        caixaAviso.center = (screen.get_width() // 2, 70)
        pygame.draw.rect(screen, (170, 0, 0), caixaAviso)
        pygame.draw.rect(screen, (0, 0, 0), caixaAviso, 1)
        screen.blit(textoAviso, (caixaAviso.x + 15, caixaAviso.y + 9))
        avisoTime = avisoTime - dt
    #Fim da fase ou dialogo --> pausa o jogo e troca de tela
    if estado == "jogo" and finalEscolhido:
        if finalEscolhido == "A":
            escreverMemorias(os.listdir("fases/memorias"), 0.85)
        else:
            apagarMemorias()
        estado = "cena"
        cenaAtual, cenaDepois = (finalA if finalEscolhido == "A" else finalB), "fim"
        cenaI, cenaTempo = 0, 0
        fimTempo = 0
        dialogos = []
    if estado == "jogo" and (perdeu or venceu or dialogos):
        if venceu and not perdeu:
            escreverMemorias(arquivosFase, nivelCorrupcao())
        fundoPausa = screen.copy()
        if perdeu or venceu:
            escurecer = pygame.Surface(screen.get_size())
            escurecer.set_alpha(140)
            fundoPausa.blit(escurecer, (0, 0))
            estado = "derrota" if perdeu else "vitoria"
            focoDerrota = 0
            vitoriaTempo = 0
            resultadoFase = ((tempoJogo - tempoInicioFase) / 1000, limiteCtrlz - usosCtrlz, vidas)
            if not perdeu and cenaFimFase:
                estado = "cena"
                cenaAtual, cenaDepois = cenaFimFase, "vitoria"
                cenaI, cenaTempo = 0, 0
        else:
            estado = "dialogo"
            dialogoTempo = 0
    pygame.display.update()
