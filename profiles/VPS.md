# Aplicações em VPS · avaliação de Ubuntu LTS

Prefira uma versão LTS suportada durante o horizonte do projeto. Confirme arquitetura de CPU, suporte dos pacotes necessários, região e residência de dados. Compare com serviço gerenciado ou nenhuma VPS. Não contrate por preço promocional isolado.

| Cotação com data e moeda | CPU, RAM, disco, IOPS e banda | Região, tráfego e excedente | Backup, suporte e recuperação | Entrada, renovação e custo total |
|---|---|---|---|---|
| [Contabo](https://contabo.com/en/vps/) | [plano] | [limites] | [condições] | [impostos e extras] |
| [Hostinger](https://www.hostinger.com/vps-hosting) | [plano] | [limites] | [condições] | [impostos e extras] |

Converta prazos e moedas para a mesma base. Registre compromisso mínimo, valor pago antecipadamente, custo mensal equivalente, licenças, IP, monitoramento e trabalho humano. Relacione [capacidade](CAPACITY.md) medida ao orçamento. Uma única máquina não fornece alta disponibilidade.

## Antes de operar

1. Registre provisionamento reproduzível, patches, reinício supervisionado, DNS, TLS, proxy, rede privada e volumes persistentes. Restrinja administração a rede autorizada, chave individual, host verificado e conta dedicada. Planeje acesso de recuperação antes de restringir login.
2. Escolha systemd ou containers conforme manutenção. Evite execução como root e acesso amplo ao socket do Docker. Valide portas expostas em IPv4 e IPv6 inclusive na camada de containers. Portas publicadas podem contornar regras do UFW. Não exponha banco, painel ou API administrativa por conveniência.
3. Separe segredos do código, proteja backups externos e teste restauração isolada com tempos medidos. Acompanhe espaço, inodes, memória, CPU, certificados, logs, erros, latência e custo. Configure responsável por alertas.
4. Em homologação, faça o servidor obter o artefato pelo digest aprovado com permissão de leitura. Serialize versões, confirme origem, saúde, versão e smoke. Em falha, interrompa promoção, preserve evidência e recupere conforme [release](RELEASE.md). Nunca deduza sucesso só pelo fim de um comando.
