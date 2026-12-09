#  Changelog de Segurança

## Revisão de dezembro de 2026

### Validação dos alvos de bloqueio automático
**Problema**: `block_ip` e `isolate_endpoint` repassavam ao `iptables` o IP que vinha do alerta, sem validação.
Um alerta com origem `0.0.0.0/0` bloquearia todo o tráfego do host, e um valor iniciado por `-` seria lido como opção.

**Solução**: `parse_blockable_ip()` só aceita um IP único e recusa redes, loopback, endereço não especificado,
multicast e link-local. O `iptables` é chamado pelo caminho absoluto, sem shell. Identificadores que não são IP
(hostnames) ficam apenas registrados, sem regra de firewall.

**Arquivos**: `src/infrastructure/services/response_automation.py`, testes em `tests/infrastructure/test_response_automation_safety.py`

### Injeção de código na varredura automática
**Problema**: `auto_scan_files.sh` montava código Python com o nome do arquivo interpolado. Um arquivo com aspas
no nome executaria código arbitrário.

**Solução**: o caminho é passado como argumento para `python -m src.presentation.cli.scan_file`, e o `clamscan`
recebe `--` antes do caminho para que nomes como `-arquivo` não virem opções.

### Remoção de chamadas via shell
`os.popen('systemctl ...')` no dashboard foi trocado por `subprocess.run` com lista de argumentos e timeout.
`except:` genéricos passaram a capturar exceções específicas ou a registrar o erro em log.

---

## Correções Aplicadas

###  1. Ofuscação de IPs Privados
**Problema**: IPs da rede interna (192.168.x.x, 10.x.x.x, 172.16-31.x.x) eram expostos completos.

**Solução**: 
- Função `mask_ip()` que ofusca IPs privados
- IPs privados agora aparecem como `*.100` (apenas último octeto)
- IPs públicos continuam visíveis (são externos mesmo)

**Arquivos modificados**: `app.py`

###  2. CORS Configurado
**Problema**: CORS aberto permitia requisições de qualquer origem.

**Solução**:
- CORS configurado apenas para localhost/127.0.0.1
- Em produção, deve-se configurar com domínios específicos

**Arquivos modificados**: `app.py`

###  3. Debug Mode Desabilitado em Produção
**Problema**: `debug=True` expõe stack traces e permite execução de código.

**Solução**:
- Variável `PRODUCTION_MODE` controla debug
- Debug desabilitado quando `FLASK_ENV != 'development'`
- Pode ser configurado via variável de ambiente

**Arquivos modificados**: `app.py`

###  4. Mensagens de Erro Genéricas
**Problema**: Erros expunham caminhos do sistema e detalhes técnicos.

**Solução**:
- Em produção, erros retornam mensagens genéricas
- Detalhes apenas em modo desenvolvimento
- Logs de erro não expõem caminhos completos

**Arquivos modificados**: `app.py`

###  5. Sanitização de Logs em Tempo Real
**Problema**: Stream de logs enviava dados completos com IPs expostos.

**Solução**:
- Função `sanitize_log_data()` filtra dados antes de enviar
- IPs são ofuscados antes de serem enviados ao frontend

**Arquivos modificados**: `app.py`

## Como Usar em Produção

1. **Definir variável de ambiente**:
   ```bash
   export FLASK_ENV=production
   # ou
   export PRODUCTION_MODE=true
   ```

2. **Configurar CORS para seu domínio**:
   Edite `app.py` linha 24:
   ```python
   "origins": ["https://seu-dominio.com", "https://www.seu-dominio.com"]
   ```

3. **Usar HTTPS**:
   Configure um proxy reverso (nginx/Apache) com SSL

4. **Firewall**:
   Limite acesso à porta 5000 apenas para IPs confiáveis

## O que Ainda Expõe Informações

 **Atenção**: Mesmo com as correções, ainda são expostos:
- **IPs públicos**: IPs externos continuam visíveis (comportamento esperado)
- **Assinaturas de alertas**: Nomes completos dos alertas (necessário para análise)
- **Portas**: Portas de origem/destino (úteis para análise)
- **Protocolos**: TCP, UDP, etc. (informação necessária)

Se precisar ofuscar também IPs públicos, modifique a função `mask_ip()`.

## Testando as Correções

1. **Verificar ofuscação de IPs**:
   ```bash
   curl http://localhost:5000/api/alerts/recent | jq '.alerts[0] | {src_ip, dest_ip}'
   ```
   IPs privados devem aparecer como `*.x`

2. **Verificar CORS**:
   Tente acessar a API de outro domínio - deve ser bloqueado

3. **Verificar erros genéricos**:
   Com `FLASK_ENV=production`, erros devem retornar mensagens genéricas

---

**Data**: 2025-10-31  
**Versão**: 1.1.0-security

