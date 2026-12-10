# linhadesintra.pt

Site com o estado da Linha de Sintra: próximas partidas, atrasos, supressões, hora de chegada e diagrama do percurso com os comboios em tempo real.

Created by odiogo

## Como funciona

- `public/index.html`: o site.
- `src/index.js`: o worker. De 2 em 2 minutos vai buscar à Infraestruturas de Portugal (IP) as partidas e chegadas de todas as estações da linha e guarda o resultado. O site lê esse resultado em `/api/snapshot`, por isso nunca fica à espera da IP, que é lenta.
- Se o site for aberto sem o worker (por exemplo, como ficheiro solto), entra em **modo de demonstração**, com comboios simulados.

## Como é publicado

O worker `linhadesintra` na Cloudflare está ligado a este repositório (Workers Builds): cada push para `main` é publicado automaticamente com `npx wrangler deploy`. O armazenamento KV é criado sozinho na primeira publicação.

## Notas

- Os dados vêm de endpoints públicos mas não oficiais da IP. Podem mudar sem aviso. Se o site deixar de atualizar, é aí que se deve procurar primeiro.
- Os pedidos estão limitados a um ciclo a cada 2 minutos (cerca de 20 pedidos por ciclo), para não sobrecarregar a IP e para ficar dentro do plano gratuito da Cloudflare.
- Para forçar uma atualização à mão: `npx wrangler secret put REFRESH_KEY` (escolhe uma palavra secreta) e depois abre `/api/refresh?key=A_TUA_PALAVRA`.
