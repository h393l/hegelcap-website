# Hegel Capital website

The public site at www.hegelcap.com. It is plain HTML and CSS with no build step.

- `site/index.html`: the landing page
- `site/style.css`: all styles, in the Hegel portal style (masthead, #F7F7F7 page, green #007A3D kicker, Inter)
- `site/404.html`: the not-found page
- `site/assets/`: images
- `hosting.json`: Firebase Hosting settings. Old addresses (/login, /portal, /admin) redirect to https://access.hegelcap.com/.
- `publish.py`: publishes to Firebase Hosting (site `hegel-capital`, project `hegel-capital`)

## Publish (Google Cloud Shell)

```
git pull
python3 publish.py preview   # private preview link, live site untouched
python3 publish.py live      # www.hegelcap.com, asks for confirmation
```

Firebase keeps every earlier version. To undo a release: Firebase console > hegel-capital > Hosting > Release history > Rollback.

Rebuilt on 12-12-2026 from the previous compiled site, which was a React app, with the same text, layout, colours and fonts. The previous site's /login, /portal and /admin pages were part of an older Firebase-based partner portal, now replaced by access.hegelcap.com. Its Firebase data, if any, was not touched.
