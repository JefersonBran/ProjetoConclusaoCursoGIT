"""Sistema de Biblioteca - exemplo de Programação Orientada a Objetos em Python.

Todo o comportamento do programa está em classes. Conceitos usados:
abstração, encapsulamento, herança, polimorfismo e tratamento de exceções.
"""

from abc import ABC, abstractmethod
from datetime import date, timedelta


# ---------------------------------------------------------------------------
# Exceções do domínio
# ---------------------------------------------------------------------------
class BibliotecaError(Exception):
    """Erro base do sistema."""


class NaoEncontradoError(BibliotecaError):
    """Item, usuário ou empréstimo inexistente."""


class ItemIndisponivelError(BibliotecaError):
    """Item já está emprestado."""


class CadastroDuplicadoError(BibliotecaError):
    """Já existe item ou usuário com o mesmo código/matrícula."""


class LimiteEmprestimosError(BibliotecaError):
    """Usuário atingiu o limite de empréstimos simultâneos."""


# ---------------------------------------------------------------------------
# Itens do acervo (classe abstrata + subclasses)
# ---------------------------------------------------------------------------
class Item(ABC):
    """Classe abstrata que representa qualquer item do acervo."""

    def __init__(self, codigo: str, titulo: str):
        self._codigo = codigo
        self._titulo = titulo
        self._disponivel = True

    @property
    def codigo(self) -> str:
        return self._codigo

    @property
    def titulo(self) -> str:
        return self._titulo

    @property
    def disponivel(self) -> bool:
        return self._disponivel

    @property
    @abstractmethod
    def prazo_dias(self) -> int:
        """Prazo de empréstimo, em dias."""

    @property
    @abstractmethod
    def multa_diaria(self) -> float:
        """Valor da multa por dia de atraso."""

    @abstractmethod
    def descricao(self) -> str:
        """Descrição detalhada do item."""

    def emprestar(self) -> None:
        if not self._disponivel:
            raise ItemIndisponivelError(f"'{self._titulo}' já está emprestado.")
        self._disponivel = False

    def devolver(self) -> None:
        self._disponivel = True

    def __str__(self) -> str:
        status = "disponível" if self._disponivel else "emprestado"
        return f"[{self._codigo}] {self.descricao()} ({status})"


class Livro(Item):
    def __init__(self, codigo: str, titulo: str, autor: str):
        super().__init__(codigo, titulo)
        self._autor = autor

    @property
    def prazo_dias(self) -> int:
        return 14

    @property
    def multa_diaria(self) -> float:
        return 1.50

    def descricao(self) -> str:
        return f"Livro: {self._titulo}, de {self._autor}"


class Revista(Item):
    def __init__(self, codigo: str, titulo: str, edicao: int):
        super().__init__(codigo, titulo)
        self._edicao = edicao

    @property
    def prazo_dias(self) -> int:
        return 7

    @property
    def multa_diaria(self) -> float:
        return 1.00

    def descricao(self) -> str:
        return f"Revista: {self._titulo}, edição {self._edicao}"


class DVD(Item):
    def __init__(self, codigo: str, titulo: str, duracao_min: int):
        super().__init__(codigo, titulo)
        self._duracao_min = duracao_min

    @property
    def prazo_dias(self) -> int:
        return 3

    @property
    def multa_diaria(self) -> float:
        return 3.00

    def descricao(self) -> str:
        return f"DVD: {self._titulo} ({self._duracao_min} min)"


# ---------------------------------------------------------------------------
# Usuários (herança + polimorfismo no limite de empréstimos)
# ---------------------------------------------------------------------------
class Usuario:
    LIMITE_EMPRESTIMOS = 3

    def __init__(self, matricula: str, nome: str):
        self._matricula = matricula
        self._nome = nome
        self._emprestimos_ativos: list["Emprestimo"] = []

    @property
    def matricula(self) -> str:
        return self._matricula

    @property
    def nome(self) -> str:
        return self._nome

    @property
    def emprestimos_ativos(self) -> list["Emprestimo"]:
        return list(self._emprestimos_ativos)

    def pode_emprestar(self) -> bool:
        return len(self._emprestimos_ativos) < self.LIMITE_EMPRESTIMOS

    def registrar_emprestimo(self, emprestimo: "Emprestimo") -> None:
        if not self.pode_emprestar():
            raise LimiteEmprestimosError(
                f"{self._nome} atingiu o limite de {self.LIMITE_EMPRESTIMOS} empréstimos."
            )
        self._emprestimos_ativos.append(emprestimo)

    def remover_emprestimo(self, emprestimo: "Emprestimo") -> None:
        self._emprestimos_ativos.remove(emprestimo)

    def __str__(self) -> str:
        return f"{self.__class__.__name__} {self._nome} ({self._matricula})"


class Aluno(Usuario):
    LIMITE_EMPRESTIMOS = 3


class Professor(Usuario):
    LIMITE_EMPRESTIMOS = 5


# ---------------------------------------------------------------------------
# Empréstimo
# ---------------------------------------------------------------------------
class Emprestimo:
    def __init__(self, item: Item, usuario: Usuario, data_emprestimo: date):
        self._item = item
        self._usuario = usuario
        self._data_emprestimo = data_emprestimo
        self._data_prevista = data_emprestimo + timedelta(days=item.prazo_dias)
        self._data_devolucao: date | None = None

    @property
    def item(self) -> Item:
        return self._item

    @property
    def usuario(self) -> Usuario:
        return self._usuario

    @property
    def data_prevista(self) -> date:
        return self._data_prevista

    @property
    def ativo(self) -> bool:
        return self._data_devolucao is None

    @property
    def dias_restantes(self) -> int:
        return (self._data_prevista - date.today()).days

    def finalizar(self, data_devolucao: date) -> float:
        """Registra a devolução e retorna o valor da multa (0 se no prazo)."""
        self._data_devolucao = data_devolucao
        dias_atraso = max(0, (data_devolucao - self._data_prevista).days)
        return dias_atraso * self._item.multa_diaria

    def __str__(self) -> str:
        if self.ativo and self.dias_restantes >= 0:
           situacao = f"ativo, {self.dias_restantes} dia(s) restante(s)"
        elif self.ativo:
           situacao = f"ATRASADO há {-self.dias_restantes} dia(s)"
        else:
           situacao = f"devolvido em {self._data_devolucao}"
        return (
            f"{self._item.titulo} -> {self._usuario.nome} | "
            f"prazo: {self._data_prevista} | {situacao}"
        )


# ---------------------------------------------------------------------------
# Biblioteca (classe que coordena tudo)
# ---------------------------------------------------------------------------
class Biblioteca:
    def __init__(self, nome: str):
        self._nome = nome
        self._acervo: dict[str, Item] = {}
        self._usuarios: dict[str, Usuario] = {}
        self._emprestimos: list[Emprestimo] = []

    def cadastrar_item(self, item: Item) -> None:
        if item.codigo in self._acervo:
            raise CadastroDuplicadoError(f"Já existe um item com o código '{item.codigo}'.")
        self._acervo[item.codigo] = item

    def cadastrar_usuario(self, usuario: Usuario) -> None:
        if usuario.matricula in self._usuarios:
            raise CadastroDuplicadoError(f"Já existe um usuário com a matrícula '{usuario.matricula}'.")
        self._usuarios[usuario.matricula] = usuario

    def itens(self) -> list[Item]:
        return list(self._acervo.values())

    def usuarios(self) -> list[Usuario]:
        return list(self._usuarios.values())

    def _buscar_item(self, codigo: str) -> Item:
        if codigo not in self._acervo:
            raise NaoEncontradoError(f"Item '{codigo}' não encontrado.")
        return self._acervo[codigo]

    def _buscar_usuario(self, matricula: str) -> Usuario:
        if matricula not in self._usuarios:
            raise NaoEncontradoError(f"Usuário '{matricula}' não encontrado.")
        return self._usuarios[matricula]

    def emprestar(self, codigo: str, matricula: str, data: date | None = None) -> Emprestimo:
        item = self._buscar_item(codigo)
        usuario = self._buscar_usuario(matricula)
        if not usuario.pode_emprestar():
            raise LimiteEmprestimosError(
                f"{usuario.nome} atingiu o limite de {usuario.LIMITE_EMPRESTIMOS} empréstimos."
            )
        item.emprestar()  # lança erro se indisponível
        emprestimo = Emprestimo(item, usuario, data or date.today())
        usuario.registrar_emprestimo(emprestimo)
        self._emprestimos.append(emprestimo)
        return emprestimo

    def devolver(self, codigo: str, data: date | None = None) -> float:
        for emprestimo in self._emprestimos:
            if emprestimo.item.codigo == codigo and emprestimo.ativo:
                multa = emprestimo.finalizar(data or date.today())
                emprestimo.item.devolver()
                emprestimo.usuario.remover_emprestimo(emprestimo)
                return multa
        raise NaoEncontradoError(f"Nenhum empréstimo ativo para o item '{codigo}'.")

    def itens_disponiveis(self) -> list[Item]:
        return [i for i in self._acervo.values() if i.disponivel]

    def emprestimos_ativos(self) -> list[Emprestimo]:
        return [e for e in self._emprestimos if e.ativo]

    @property
    def nome(self) -> str:
        return self._nome


# ---------------------------------------------------------------------------
# Aplicação: roda uma demonstração do sistema
# ---------------------------------------------------------------------------
class Aplicacao:
    def __init__(self):
        self._biblioteca = Biblioteca("Biblioteca Central")

    def _preparar_dados(self) -> None:
        b = self._biblioteca
        b.cadastrar_item(Livro("L001", "Clean Code", "Robert C. Martin"))
        b.cadastrar_item(Livro("L002", "Introdução a Algoritmos", "Thomas Cormen"))
        b.cadastrar_item(Revista("R001", "Superinteressante", 450))
        b.cadastrar_item(DVD("D001", "Matrix", 136))
        b.cadastrar_usuario(Aluno("2024001", "Ana"))
        b.cadastrar_usuario(Professor("P001", "Carlos"))

    def _executar_passo(self, descricao: str, acao) -> None:
        """Executa uma ação e exibe o resultado ou o erro de negócio."""
        try:
            resultado = acao()
            print(f"OK    | {descricao}" + (f" -> {resultado}" if resultado is not None else ""))
        except BibliotecaError as erro:
            print(f"ERRO  | {descricao} -> {erro}")

    def executar(self) -> None:
        b = self._biblioteca
        self._preparar_dados()
        hoje = date.today()

        print(f"=== {b.nome} ===\n")
        print("Acervo disponível:")
        for item in b.itens_disponiveis():
            print(f"  {item}")

        print("\nOperações:")
        self._executar_passo("Ana pega L001", lambda: b.emprestar("L001", "2024001", hoje))
        self._executar_passo("Carlos tenta pegar L001 (já emprestado)", lambda: b.emprestar("L001", "P001", hoje))
        self._executar_passo("Ana pega R001", lambda: b.emprestar("R001", "2024001", hoje))
        self._executar_passo("Ana pega D001", lambda: b.emprestar("D001", "2024001", hoje))
        self._executar_passo("Ana tenta pegar L002 (limite de 3)", lambda: b.emprestar("L002", "2024001", hoje))
        self._executar_passo("Empréstimo de item inexistente", lambda: b.emprestar("X999", "P001", hoje))

        atraso = hoje + timedelta(days=6)  # DVD tem prazo de 3 dias -> 3 dias de atraso
        self._executar_passo(
            "Devolução do DVD D001 com 3 dias de atraso",
            lambda: f"multa R$ {b.devolver('D001', atraso):.2f}",
        )
        self._executar_passo(
            "Devolução do livro L001 no prazo",
            lambda: f"multa R$ {b.devolver('L001', hoje + timedelta(days=10)):.2f}",
        )

        print("\nEmpréstimos ativos:")
        for emprestimo in b.emprestimos_ativos():
            print(f"  {emprestimo}")


# ---------------------------------------------------------------------------
# Menu interativo
# ---------------------------------------------------------------------------
class Menu:
    """Interface de terminal: o usuário escolhe as operações do sistema."""

    def __init__(self):
        self._biblioteca = Biblioteca("Biblioteca Central")
        self._acoes = {
            "1": ("Listar acervo", self._listar_acervo),
            "2": ("Cadastrar item", self._cadastrar_item),
            "3": ("Cadastrar usuário", self._cadastrar_usuario),
            "4": ("Listar usuários", self._listar_usuarios),
            "5": ("Emprestar item", self._emprestar),
            "6": ("Devolver item", self._devolver),
            "7": ("Empréstimos ativos", self._listar_emprestimos),
            "8": ("Executar demonstração automática", self._demonstracao),
        }
        self._popular_dados()

    # --- infraestrutura -----------------------------------------------------
    def _popular_dados(self) -> None:
        b = self._biblioteca
        b.cadastrar_item(Livro("L001", "Clean Code", "Robert C. Martin"))
        b.cadastrar_item(Livro("L002", "Introdução a Algoritmos", "Thomas Cormen"))
        b.cadastrar_item(Revista("R001", "Superinteressante", 450))
        b.cadastrar_item(DVD("D001", "Matrix", 136))
        b.cadastrar_usuario(Aluno("2024001", "Ana"))
        b.cadastrar_usuario(Professor("P001", "Carlos"))

    def _exibir_menu(self) -> None:
        print("\n--- MENU ---")
        for chave, (descricao, _) in self._acoes.items():
            print(f"{chave} - {descricao}")
        print("0 - Sair")

    @staticmethod
    def _ler_texto(rotulo: str) -> str:
        while True:
            texto = input(f"{rotulo}: ").strip()
            if texto:
                return texto
            print("Valor obrigatório.")

    @classmethod
    def _ler_inteiro(cls, rotulo: str) -> int:
        while True:
            try:
                return int(cls._ler_texto(rotulo))
            except ValueError:
                print("Digite um número inteiro.")

    @staticmethod
    def _ler_data_opcional(rotulo: str) -> date | None:
        while True:
            texto = input(f"{rotulo} (AAAA-MM-DD, Enter = hoje): ").strip()
            if not texto:
                return None
            try:
                return date.fromisoformat(texto)
            except ValueError:
                print("Data inválida. Use o formato AAAA-MM-DD.")

    # --- ações --------------------------------------------------------------
    def _listar_acervo(self) -> None:
        itens = self._biblioteca.itens()
        if not itens:
            print("Acervo vazio.")
        for item in itens:
            print(f"  {item}")

    def _cadastrar_item(self) -> None:
        tipo = self._ler_texto("Tipo (1-Livro, 2-Revista, 3-DVD)")
        if tipo not in ("1", "2", "3"):
            print("Tipo inválido.")
            return
        codigo = self._ler_texto("Código").upper()
        titulo = self._ler_texto("Título")
        if tipo == "1":
            item = Livro(codigo, titulo, self._ler_texto("Autor"))
        elif tipo == "2":
            item = Revista(codigo, titulo, self._ler_inteiro("Edição"))
        else:
            item = DVD(codigo, titulo, self._ler_inteiro("Duração (min)"))
        self._biblioteca.cadastrar_item(item)
        print(f"Item cadastrado: {item}")

    def _cadastrar_usuario(self) -> None:
        tipo = self._ler_texto("Tipo (1-Aluno, 2-Professor)")
        if tipo not in ("1", "2"):
            print("Tipo inválido.")
            return
        matricula = self._ler_texto("Matrícula").upper()
        nome = self._ler_texto("Nome")
        usuario = Aluno(matricula, nome) if tipo == "1" else Professor(matricula, nome)
        self._biblioteca.cadastrar_usuario(usuario)
        print(f"Usuário cadastrado: {usuario}")

    def _listar_usuarios(self) -> None:
        usuarios = self._biblioteca.usuarios()
        if not usuarios:
            print("Nenhum usuário cadastrado.")
        for usuario in usuarios:
            ativos = len(usuario.emprestimos_ativos)
            print(f"  {usuario} - {ativos}/{usuario.LIMITE_EMPRESTIMOS} empréstimos")

    def _emprestar(self) -> None:
        codigo = self._ler_texto("Código do item").upper()
        matricula = self._ler_texto("Matrícula do usuário").upper()
        emprestimo = self._biblioteca.emprestar(codigo, matricula)
        print(f"Empréstimo realizado. Devolver até {emprestimo.data_prevista}.")

    def _devolver(self) -> None:
        codigo = self._ler_texto("Código do item").upper()
        data = self._ler_data_opcional("Data da devolução")
        multa = self._biblioteca.devolver(codigo, data)
        print(f"Devolução registrada. Multa: R$ {multa:.2f}")

    def _listar_emprestimos(self) -> None:
        ativos = self._biblioteca.emprestimos_ativos()
        if not ativos:
            print("Nenhum empréstimo ativo.")
        for emprestimo in ativos:
            print(f"  {emprestimo}")

    def _demonstracao(self) -> None:
        print()
        Aplicacao().executar()

    # --- laço principal -----------------------------------------------------
    def executar(self) -> None:
        print(f"=== {self._biblioteca.nome} ===")
        try:
            while True:
                self._exibir_menu()
                opcao = input("Escolha uma opção: ").strip()
                if opcao == "0":
                    print("Até logo!")
                    return
                if opcao not in self._acoes:
                    print("Opção inválida.")
                    continue
                try:
                    self._acoes[opcao][1]()
                except BibliotecaError as erro:
                    print(f"Erro: {erro}")
        except (EOFError, KeyboardInterrupt):
            print("\nEncerrado.")


if __name__ == "__main__":
    Menu().executar()
