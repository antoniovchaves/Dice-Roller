Claro — vou **reforçar o README** com a parte de **instalar Python e pip** em Windows, macOS e Linux.
Aqui está a versão completa e final:

---

## 🎲 Dice Roller — Interface Interativa

Este projeto permite **rolar dados de RPG** (d4, d6, d8, d12, d20) com **visual 3D personalizado**, mostrando cada face com brilho e textura.
A interface roda direto no navegador usando **Streamlit**.

---

### ✅ Requisitos

-   **Python 3.9 ou superior**
-   **pip** (gerenciador de pacotes do Python)

Se você ainda **não tem Python ou pip**, siga abaixo:

---

### 🐍 Instalando Python + pip

#### **Windows**

1. Baixe o instalador oficial:
   [https://www.python.org/downloads/](https://www.python.org/downloads/)

2. **IMPORTANTE:** Durante a instalação, marque esta opção antes de continuar:

    ```
    ✅ Add Python to PATH
    ```

3. Após instalar, teste no terminal (CMD ou PowerShell):

    ```bash
    python --version
    pip --version
    ```

#### **macOS**

```bash
brew install python
```

ou, se não tiver brew:
[https://brew.sh/](https://brew.sh/)

Depois teste:

```bash
python3 --version
pip3 --version
```

#### **Linux (Ubuntu / Debian)**

```bash
sudo apt update
sudo apt install python3 python3-pip -y
```

---

### 📦 Instalação do Projeto

Depois de extrair o ZIP:

1. Abra o terminal dentro da pasta do projeto.
2. Instale as dependências:

```bash
pip install -r requirements.txt
```

_(Use `pip3` se estiver no macOS / Linux.)_

---

### ▶️ Executando a Aplicação

```bash
streamlit run app.py
```

O navegador abrirá automaticamente.
Se não abrir:

```
http://localhost:8501
```

---

### 📁 Estrutura Recomendada do Projeto

```
📂 projeto/
│ app.py
│ requirements.txt
│ README.md
│
└── 📂 dados/
    ├── 📂 d4/
    ├── 📂 d6/
    ├── 📂 d8/
    ├── 📂 d12/
    └── 📂 d20/
```

Cada pasta deve conter imagens nomeadas:

```
1.png
2.png
3.png
...
```

---

### 🧠 Sobre a Aleatoriedade

As rolagens usam um **CSPRNG (Cryptographically Secure Random Generator)**, garantindo:

-   Resultados **não previsíveis**
-   **Distribuição uniforme**
-   Sem viés de módulo ou truncagem

Ou seja: **o dado é realmente justo.** 🎯

---

### 👤 Autor

Feito por **Antônio Vasconcellos Chaves**, com muito carinho e nerdice.
Uso recreativo + estatístico.

---
