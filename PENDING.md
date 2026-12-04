# Pendências antes/depois da entrega

Checklist do que ainda depende de dado real ou decisão humana. Nada aqui **quebra** o site — são substituições de placeholder.

---

## Rotina semanal (enquanto a obra corre)

Três coisas se atualizam sozinhas conforme os arquivos aparecem. Nenhuma exige editar HTML.

### Diário de obra → `assets/diario.json`
Registrar a semana nova copiando um bloco de `entradas` e ajustando os campos.
O próprio arquivo traz as instruções no topo. O status (concluída / em andamento /
prevista) sai da data, não precisa preencher.

### Fotos da maquete → `assets/img/maquete/`
Numerar em sequência: `maquete-01.jpg`, `maquete-02.jpg`… O site varre a pasta e
monta a galeria. Detalhes em `LEIA-ME.txt` dentro da pasta.

### Vídeos da maquete → `assets/video/maquete/`
Mesma lógica: `maquete-video-01.mp4`, `-02.mp4`…

### Documentos do TCC → `assets/docs/`
Já publicados e visíveis no fim da seção Diário, em abas:

- `diario-de-obra.pdf` — diário com relatório fotográfico (95 págs., 12 MB)
- `tcc-churrasqueira.pdf` — monografia em formato ABNT (122 págs., 20 MB)
- `relatorio-tecnico-area-gourmet.pdf` — relatório técnico (41 págs., 6,2 MB)
- `plantas-e-cortes.pdf` — plantas, cortes e fachadas (10 págs., 4,4 MB)

Versões de 04/12/2026.

Quando uma versão nova sair, é só substituir o arquivo mantendo o nome — o
tamanho exibido no site se atualiza sozinho. Para acrescentar outro documento,
copiar um `<button>` em `.pdf-abas` no `index.html` e ajustar `data-pdf` e
`data-titulo`; documento sem arquivo publicado aparece desativado.

### Fotos novas da obra → `assets/img/obra/`
Essas ainda entram manualmente no `index.html`, na aba "Obra" da galeria, seguindo
a numeração existente (`obra-36.jpg` em diante). Depois é só referenciar o caminho
no `diario.json` da semana correspondente.

---

## Precisam ser preenchidos antes do deploy final

### 1. ~~Nome completo do integrante "Cesar"~~ — resolvido em 04/12/2026
Nome tirado da monografia: **Cesar Daniel Martins** (iniciais CM).

No documento assinado só consta o primeiro nome (a assinatura parece "Martins").
Confirmar o nome completo e corrigir em três lugares do `index.html`:
o `<h4>` dentro de `.pessoa`, a frente "Pintura e acabamento" em `.frentes`,
e a lista `creator` do JSON-LD no `<head>`. Em `banca.html`, corrigir a frente
"Pintura e acabamento".

### 2. Conferir a transcrição das responsabilidades (crítico)
As 41 responsabilidades foram transcritas da foto do termo assinado. Vale a turma
conferir nome por nome antes da banca — principalmente grafias como
"Jenifer Abigail", "Hadassa Francini", "Ivaneide Pereira Sobreira" e
"Pedrito de Jesus Santos".

### 3. ~~Medidas~~ — resolvido em 04/12/2026
Atualização 04/12/2026: a monografia e o relatório técnico definem o espaço como
4,12 × 3,20 m = 13,18 m², então essa medida fica como está. A altura da chaminé
não aparece em nenhum PDF; a turma confirmou **3,15 m** (valor do Revit), já aplicado no site.

Texto original da pendência:
O modelo 3D agora é o do projeto executivo, e duas medidas do texto não batem com ele:

- A página diz **4,12 × 3,20 m** como "dimensões do espaço em planta". No Revit isso é
  a **área coberta**; o piso inteiro mede 4,12 × 8,34 m. Vale decidir qual das duas o
  texto quer citar e ajustar a legenda.
- A página diz **2,70 m** de altura total com chaminé. No modelo a chaminé sobe
  **3,15 m** acima do piso.

Conferir com o projeto impresso qual valor vale antes da banca.

### 4. ~~Plantas de instalações prediais~~ — resolvido em 04/12/2026
Publicadas em `assets/docs/`: `planta-eletrica.pdf`, `corte-aa-eletrica.pdf`,
`planta-hidraulica.pdf`, `corte-aa-hidraulica.pdf`. Aparecem em `#tec-instalacoes`
e na página da banca.

### 5. ~~Valores reais da Curva S~~ — resolvido em 04/12/2026
A Curva S (que mostrava R$ 2.180 · 17,5% como estimativa) foi removida do
cronograma. Na banca, o card de orçamento passou a mostrar o total da CPU,
R$ 24.069,19, tirado do relatório técnico (materiais previstos R$ 8.377,71;
gasto estimado ≈ R$ 3.500,00). Se quiser a curva de volta, os dados reais estão
na Tabela 4 do relatório técnico.

Texto original:
Em `index.html`, seção `#cronograma`, subtítulo "Curva S · físico-financeiro":
- **Total previsto**: `R$ 12.480,00` (estimativa) — trocar pelo orçamento real
- **Executado atual**: `R$ 2.180 · 17,5%` (estimativa) — trocar pelo real
- Os pontos do SVG (`<path d="M ..."`) desenham a curva. Se o real desviar muito, ajustar os pontos.

## Podem esperar (não bloqueiam deploy)

### 6. Fotos "bastidores" pro easter egg
Ainda não implementado. Se quiser adicionar Konami code revelando fotos casuais da turma, mandar 4-6 fotos informais.

### 7. Trilha sonora ambiente
Ainda não implementado. Precisa de MP3 curto (~30s em loop) ou skip definitivo.

### 8. Comparativo com TCCs anteriores
Ainda não implementado. Precisa da lista dos TCCs referência da ETEC.

### 9. Contatos dos autores
Os links de LinkedIn/Instagram foram removidos junto com a estrutura antiga da ficha
técnica. Se quiser reintroduzir agora que são 16 pessoas, vale decidir antes se todos
querem ter perfil exposto no site.

## Depois da entrega (04/12/2026)

- **Atualizar o cronograma** — remover contingência não usada, ou marcar entrega como concluída
- **Adicionar "Placa comemorativa"** — bloco com data de inauguração
- **Fotos finais** — do espaço em uso pela primeira vez
- **Depoimentos** — 2-3 falas curtas da turma sobre a experiência
- **PDF do relatório final** — gerado com `node tools/gen-pdf.mjs URL_REAL`

## Textos escritos como rascunho — revisar com a turma

Três blocos foram redigidos como ponto de partida e estão marcados com `TODO` no
`index.html`. Não são falas de ninguém em particular; convém a turma reescrever
com a própria voz antes da apresentação.

- **Manifesto** (`#projeto`) — parágrafo de abertura sobre a motivação do grupo
- **Diário de obra** (`assets/diario.json`) — os relatos das semanas 1 a 3 foram
  deduzidos do que as fotos mostram, não de registro escrito pela turma
- **Etapas da maquete** (`#maquete`) — escala, base, materiais e o texto das quatro
  etapas são uma reconstrução plausível, não dados conferidos

## Conferir com a turma (achados de 04/12/2026)

- **Orientação**: os documentos grafam "Marcus Rodolpho de Lacerda Trippe"; o site
  usa "Prof. Marcus Trippe". "Prof. Neide Araújo" (no diário, "Risoneide Araujo
  Sousa") fica como Neide — confirmado pela turma.
- **16 ou 17 alunos?** O relatório técnico fala em "17 alunos" (arrecadação de
  17 × R$ 100,00); o site lista 16 integrantes.
- **Manifesto** em `#projeto`: agora é trecho literal da conclusão do relatório
  técnico. Se a turma quiser um texto próprio, trocar ali.
- **Telefones públicos**: os integrantes autorizaram a publicação (confirmado em 04/12/2026).
