# 💻 Projeto Rastro — Controle e Inventário de Notebooks

Aplicação web desenvolvida em **Python (Flask)** e **SQLite** para o controle, rastreabilidade e gestão de movimentações (empréstimos, devoluções, observações físicas e envios ao bazar) dos notebooks recebidos pelo **Projeto Rastro**.

---

## ✨ Funcionalidades

- **Cadastro automático via coletor (pendrive):** recebe especificações de hardware pela API sem necessidade de digitação manual[cite: 6, 7].
- **Geração de etiqueta interna:** cria códigos únicos sequenciais (`PR-001`, `PR-002`, ...) e evita duplicidade pelo serial da BIOS[cite: 6, 7].
- **Identificação de armazenamento:** compatível com detecção de tipo e capacidade (NVMe, SSD, HD).
- **Controle de movimentações:** registra empréstimos, devoluções, envios e retornos do bazar com histórico completo[cite: 6, 7].
- **Observações de manutenção:** campo dedicado para registrar condições físicas do equipamento[cite: 6, 7].
- **Operação 100% offline:** HTML, CSS e JavaScript locais, sem dependência de CDNs ou fontes externas.

---

## 🔒 Compatibilidade preservada (versão refatorada)

- Endpoint da API `POST /api/notebooks` utilizado pelo coletor via pendrive.
- Campos esperados: `serial_fabricante`, `fabricante`, `modelo`, `processador`, `ram_gb` e `armazenamento`.
- Respostas JSON, códigos HTTP e geração de etiquetas `PR-001`, etc.
- Estrutura do banco SQLite (modelos, tabelas e colunas).
- Rotas de listagem, busca, detalhes, observações, movimentação e exclusão.

---

## 📁 Estrutura do Projeto

```text
Projeto_Rastro_refatorado/
├── app.py                 # Aplicação Flask, modelos do banco e rotas
├── run.bat                # Script de inicialização no Windows
├── requirements.txt       # Dependências Python
├── templates/             # Páginas HTML com herança de base.html
├── static/
│   ├── css/style.css      # Estilos e layout do sistema
│   └── js/app.js          # Confirmações de ações
└── instance/
    └── rastro.db          # Banco SQLite local (criado em execução; não versionado)