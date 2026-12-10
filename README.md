# linhadesintra.pt

Site com o estado da Linha de Sintra: próximas partidas, atrasos, supressões, hora de chegada e diagrama do percurso com os comboios em tempo real.

Created by odiogo

## Como funciona

- `public/index.html`: o site.
- `src/index.js`: o worker. De 2 em 2 minutos vai buscar à Infraestruturas de Portugal (IP) as partidas e chegadas de todas as estações da linha e guarda o resultado. O site lê esse resultado em `/api/snapshot`, por isso nunca fica à espera da IP, que é lenta.
- Se o site for aberto sem o worker (por exemplo, como ficheiro solto), entra em **modo de demonstração**, com comboios simulados.

## Como é publicado

Cada push para `main` publica o site na Cloudflare automaticamente (GitHub Actions, `.github/workflows/deploy.yml`).
O Action precisa de dois segredos no repositório: `CLOUDFLARE_API_TOKEN` (modelo "Edit Cloudflare Workers") e `CLOUDFLARE_ACCOUNT_ID`.
O armazenamento KV é criado sozinho na primeira publicação.

O site fica primeiro em `linhadesintra.<conta>.workers.dev`. Quando os nameservers do domínio estiverem na Cloudflare, liga-se `linhadesintra.pt` acrescentando ao `wrangler.toml`:

```
routes = [ { pattern = "linhadesintra.pt", custom_domain = true } ]
```

## Notas

- Os dados vêm de endpoints públicos mas não oficiais da IP. Podem mudar sem aviso. Se o site deixar de atualizar, é aí que se deve procurar primeiro.
- Os pedidos estão limitados a um ciclo a cada 2 minutos (cerca de 20 pedidos por ciclo), para não sobrecarregar a IP e para ficar dentro do plano gratuito da Cloudflare.
- Para forçar uma atualização à mão: `npx wrangler secret put REFRESH_KEY` (escolhe uma palavra secreta) e depois abre `/api/refresh?key=A_TUA_PALAVRA`.
