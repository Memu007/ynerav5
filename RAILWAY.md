# Alojamiento

Railway despliega `main` automáticamente. El sitio es estático y no necesita compilación: Railway detecta la carpeta `public/` y publica solo su contenido. No volver a poner `index.html` en la raíz ni archivos internos dentro de `public/`.

Dominio público: https://www.yneralabs.com. Pendiente (21/12/2026): `https://yneralabs.com`, sin www, responde con un certificado que no corresponde al dominio. Se corrige en Railway → Domains y en el DNS de Namecheap.

Las URLs públicas de `canonical`, `hreflang`, `og:url`, `sitemap.xml`, `robots.txt` y `llms.txt` usan el dominio con www. Si cambia, actualizarlas en todos esos archivos.
