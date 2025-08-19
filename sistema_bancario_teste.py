from abc import ABC, abstractmethod
from datetime import datetime

class Transacao(ABC):
    @property
    @abstractmethod
    def valor(self):
        pass

    @abstractmethod
    def registrar(self, conta):
        pass

class Deposito(Transacao):
    def __init__(self, valor):
        self._valor = valor

    @property
    def valor(self):
        return self._valor

    def registrar(self, conta):
        if conta.depositar(self.valor):
            conta.historico.adicionar_transacao(self)

class Saque(Transacao):
    def __init__(self, valor):
        self._valor = valor

    @property
    def valor(self):
        return self._valor

    def registrar(self, conta):
        if conta.sacar(self.valor):
            conta.historico.adicionar_transacao(self)

class Historico:
    def __init__(self):
        self._transacoes = []

    @property
    def transacoes(self):
        return self._transacoes

    def adicionar_transacao(self, transacao):
        self._transacoes.append(
            {
                "tipo": transacao.__class__.__name__,
                "valor": transacao.valor,
                "data": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
            }
        )
    
    # Para cumprir o retorno da função extrato, o histórico precisa ser "representável"
    def __str__(self):
        if not self._transacoes:
            return "Não foram realizadas movimentações."
        
        extrato_str = ""
        for t in self._transacoes:
            extrato_str += f"{t['data']}\t{t['tipo']:<10}\t\tR$ {t['valor']:.2f}\n"
        return extrato_str

class Conta:
    def __init__(self, numero, cliente):
        self._saldo = 0.0
        self._numero = numero
        self._agencia = "0001"
        self._cliente = cliente
        self._historico = Historico()

    @classmethod
    def nova_conta(cls, cliente, numero):
        return cls(numero, cliente)

    @property
    def saldo(self):
        return self._saldo

    @property
    def numero(self):
        return self._numero

    @property
    def agencia(self):
        return self._agencia

    @property
    def cliente(self):
        return self._cliente

    @property
    def historico(self):
        return self._historico

    def sacar(self, valor):
        if valor > self._saldo:
            print("\nOperação falhou! Você não tem saldo suficiente.")
            return False
        elif valor > 0:
            self._saldo -= valor
            print("\nSaque realizado com sucesso!")
            return True
        else:
            print("\nOperação falhou! O valor informado é inválido.")
            return False
        return False

    def depositar(self, valor):
        if valor > 0:
            self._saldo += valor
            print("\nDepósito realizado com sucesso!")
            return True
        else:
            print("\nOperação falhou! O valor informado é inválido.")
            return False
        return False

class ContaCorrente(Conta):
    def __init__(self, numero, cliente, limite=500, limite_saques=3):
        super().__init__(numero, cliente)
        self._limite_valor = limite
        self._limite_saques = limite_saques

    def sacar(self, valor):
        numero_saques_realizados = len(
            [t for t in self.historico.transacoes if t["tipo"] == Saque.__name__]
        )

        if valor > self._limite_valor:
            print(f"\nOperação falhou! O valor do saque excede o limite de R$ {self._limite_valor:.2f}.")
            return False
        elif numero_saques_realizados >= self._limite_saques:
            print("\nOperação falhou! Número máximo de saques excedido.")
            return False
        else:
            return super().sacar(valor)

class PessoaFisica:
    def __init__(self, nome, data_nascimento, cpf, endereco):
        self.nome = nome
        self.data_nascimento = data_nascimento
        self.cpf = cpf
        self.endereco = endereco

class Cliente(PessoaFisica):
    def __init__(self, nome, data_nascimento, cpf, endereco):
        super().__init__(nome, data_nascimento, cpf, endereco)
        self.contas = []

    def adicionar_conta(self, conta):
        self.contas.append(conta)

def executar_deposito(conta, /, saldo, valor, extrato):
    print("\n>>>>> DEPÓSITO <<<<<")
    valor_deposito = float(input("\nInsira o valor a ser depositado: "))
    
    transacao = Deposito(valor_deposito)
    transacao.registrar(conta) # A lógica POO é chamada aqui
    
    return conta.saldo, conta.historico

def executar_saque(*, conta, saldo, valor, extrato, limite, numero_saques, limite_saques):
    print("\n>>>>> SAQUE <<<<<")
    valor_saque = float(input("\nInsira o valor a ser sacado: "))
    
    transacao = Saque(valor_saque)
    transacao.registrar(conta) # A lógica POO é chamada aqui
    
    return conta.saldo, conta.historico
    
def executar_extrato(saldo, /, *, extrato):
    print("\n>>>>> EXTRATO DE MOVIMENTAÇÕES <<<<<")
    print(extrato)
    print(f"\nSaldo atual: R$ {saldo:.2f}")
    print("========================================")

def main():
    clientes = []
    contas = []

    menu_operacoes = """
Seja bem-vindo(a) ao Sistema Bancário!

Selecione a operação desejada:

[1] Depositar
[2] Sacar
[3] Extrato
[0] Voltar

=> """
    
    menu_inicial_template = """
Seja bem-vindo(a) {nome_usuario}
Conta: {numero_nova_conta}

Selecione a operação desejada:

[1] Acessar Conta
[2] Cadastrar Nova Conta Bancária
[0] Fazer Logout (Sair)

=> """

    while True:
        login_cpf = input("\n\n>>>>> LOGIN <<<<<\n\nCaso deseje encerrar o sistema, digite '0'\n\nInsira seu CPF: ")
        if login_cpf == "0":
            break

        cliente_logado = next((c for c in clientes if c.cpf == login_cpf), None)

        if not cliente_logado:
            print("\nUsuário não encontrado. O que deseja fazer?\n\n[1] Cadastrar Usuário\n[2] Tentar Novamente")
            select = input("\nDigite a opção desejada: ")
            if select == "1":
                cpf_novo = input("Digite seu CPF (SOMENTE NÚMEROS): ")
                if any(c.cpf == cpf_novo for c in clientes):
                    print("\nJá existe um usuário cadastrado neste CPF!")
                    continue
                nome = input("Digite seu Nome Completo: ")
                data_nascimento = input("Digite sua Data de Nascimento (dd/mm/aaaa): ")
                endereco = input("Digite seu endereço (logradouro, número - bairro - cidade/sigla do estado): ")
                
                cliente_logado = Cliente(nome, data_nascimento, cpf_novo, endereco)
                clientes.append(cliente_logado)
                print("\nUsuário cadastrado com sucesso! Agora, crie sua primeira conta.")
                
                numero_nova_conta = len(contas) + 1
                numero_nova_conta_formatado = f"{numero_nova_conta:08d}"
                numero_nova_conta = f"{numero_nova_conta_formatado}-0"
                nova_conta = ContaCorrente(numero=numero_nova_conta, cliente=cliente_logado)
                contas.append(nova_conta)
                cliente_logado.adicionar_conta(nova_conta)
                print(f"\nConta Bancária cadastrada com sucesso!\nAgência: {nova_conta.agencia}\nNº: {nova_conta.numero}")

            continue

        while True: 
            contas_do_cliente = cliente_logado.contas
            if not contas_do_cliente:
                print("\nVocê ainda não possui uma conta. Cadastre uma para começar.")
                numero_nova_conta = len(contas) + 1
                numero_nova_conta_formatado = f"{numero_nova_conta:08d}"
                numero_nova_conta = f"{numero_nova_conta_formatado}-0"
                nova_conta = ContaCorrente(numero=numero_nova_conta, cliente=cliente_logado)
                contas.append(nova_conta)
                cliente_logado.adicionar_conta(nova_conta)
                print(f"\nConta Bancária cadastrada com sucesso!\nAgência: {nova_conta.agencia}\nNº: {nova_conta.numero}")
                continue

            if len(contas_do_cliente) == 1:
                conta_selecionada = contas_do_cliente[0]
            else:
                print("\nQual conta deseja utilizar?\n")
                for i, conta in enumerate(contas_do_cliente, start=1):
                    print(f"[{i}] Agência: {conta.agencia} | Conta: {conta.numero}")
                
                escolha_conta = int(input("\nDigite a opção desejada: "))
                conta_selecionada = contas_do_cliente[escolha_conta - 1]

            menu_inicial = menu_inicial_template.format(nome_usuario=cliente_logado.nome, numero_nova_conta=conta_selecionada.numero)
            escolha_inicial = input(menu_inicial)

            if escolha_inicial == "1":
                while True:
                    opcao = input(menu_operacoes)
                    if opcao == "1":
                        executar_deposito(conta_selecionada, conta_selecionada.saldo, 0, conta_selecionada.historico)
                    elif opcao == "2":
                        limite_valor = conta_selecionada._limite_valor
                        limite_saques = conta_selecionada._limite_saques
                        
                        executar_saque(
                            conta=conta_selecionada,
                            saldo=conta_selecionada.saldo,
                            valor=0,
                            extrato=conta_selecionada.historico,
                            limite=limite_valor,
                            numero_saques=0,
                            limite_saques=limite_saques
                        )
                    elif opcao == "3":
                        executar_extrato(conta_selecionada.saldo, extrato=conta_selecionada.historico)
                    elif opcao == "0":
                        break
                    else:
                        print("Operação inválida, por favor selecione novamente a operação desejada.")
            
            elif escolha_inicial == "2":
                numero_nova_conta = len(contas) + 1
                numero_nova_conta_formatado = f"{numero_nova_conta:08d}"
                numero_nova_conta = f"{numero_nova_conta_formatado}-0"
                nova_conta = ContaCorrente(numero=numero_nova_conta, cliente=cliente_logado)
                contas.append(nova_conta)
                cliente_logado.adicionar_conta(nova_conta)
                print(f"\nNova conta cadastrada com sucesso!\nAgência: {nova_conta.agencia}\nNº: {nova_conta.numero}")

            elif escolha_inicial == "0":
                break
            else:
                 print("Operação inválida. Tente novamente.")

if __name__ == "__main__":
    main()