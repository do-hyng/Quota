# Quota

[English](../README.md) · [한국어](README.ko.md) · [日本語](README.ja.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · **Português (Brasil)** · [Русский](README.ru.md)

O Quota é um widget para Windows que mostra **quanto ainda está disponível** dos limites de cinco horas e semanais do Codex, do Claude Code e do Antigravity.

[**Baixar para Windows de 64 bits**](https://github.com/do-hyng/Quota/releases/latest/download/Quota-Windows-x64.zip) · [Notas da versão](https://github.com/do-hyng/Quota/releases)

![Exemplo de saldo disponível no Quota em português do Brasil](../assets/preview-pt-BR.png)

A coluna da esquerda mostra o limite de cinco horas e a da direita, o semanal. **Se aparecer 82%, você ainda tem 82% da cota para usar.** Passe o mouse sobre o percentual para ver quanto tempo falta para o limite ser renovado.

## Primeiros passos

1. Clique com o botão direito no arquivo ZIP que você baixou e selecione **Extrair tudo**. Abra a pasta `Quota` e clique duas vezes em `Quota.exe`. Mantenha a pasta `_internal` no mesmo local do executável. Não é preciso instalar o Python.
2. Clique na engrenagem à direita e selecione **Language → Português (Brasil)**. A mudança é imediata e fica salva para a próxima vez que você abrir o widget.
3. Se você já fez login nas ferramentas abaixo, aguarde alguns segundos. Caso contrário, instale apenas as que usa e execute o comando correspondente no Terminal do Windows.

| Instalação | Comando de login | Conta |
| --- | --- | --- |
| [Codex CLI](https://developers.openai.com/codex/cli/) | `codex login` | Conta do ChatGPT |
| [Claude Code](https://code.claude.com/docs/en/quickstart) | `claude auth login` | Conta com assinatura do Claude |
| [Antigravity CLI](https://antigravity.google/docs/getting-started/?app=antigravity&tab=cli) | `agy login` | Conta do Google |

Depois de fazer login, clique em **↻**. Entrar apenas pelo site ou pelo aplicativo de chat pode não ser suficiente. Também dá para consultar a cota do Antigravity com `agy usage`.

## Como usar o widget

- Arraste o nome de um serviço para mover a janela. Clique no alfinete para mantê-la em primeiro plano. Em **Configurações**, ajuste o tamanho e a transparência.
- Os dados são atualizados a cada cinco minutos. Para atualizar manualmente, clique em **↻** ou pressione **F5**. O intervalo mínimo entre consultas ao mesmo serviço é de 30 segundos. O serviço pode exigir uma espera maior.
- Um traço (`—`) indica que não há limite específico para aquele período ou que os dados ainda não chegaram. O número em cinza ao lado de `!` é o último valor disponível. Confira o login e a assinatura do serviço.
- Clique com o botão direito para abrir o guia do usuário. Clique em **×** para sair. Se abrir `Quota.exe` de novo enquanto o widget estiver em execução, ele será reiniciado.

## Login e atualizações

O Quota é um aplicativo não oficial. Ele consulta os limites diretamente em cada serviço sem enviar mensagens aos modelos. Mudanças no login ou nas APIs internas podem interromper as consultas.

- Para o Codex, o Quota usa o login do ChatGPT salvo em `auth.json`. Ao renovar as credenciais do Claude Code, ele atualiza o arquivo `.credentials.json`.
- A cada dez segundos, o Quota verifica se as credenciais do Antigravity mudaram no Windows. Quando você troca de conta, ele descarta o saldo anterior e atualiza apenas o Antigravity. Se for preciso renovar o login ou se o Google não retornar um projeto, o Quota executa `agy usage` em segundo plano.

Para atualizar, feche o Quota, extraia a nova versão em outra pasta e ajuste os atalhos. As configurações e os últimos resultados ficam em `%LOCALAPPDATA%\Quota`. O cache não armazena tokens de autenticação. Para desinstalar, feche o widget e exclua a pasta do programa. Se quiser apagar as configurações, exclua também a pasta de dados.
