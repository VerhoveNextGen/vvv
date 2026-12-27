import os, re, shutil, sys, posixpath
src, dst = sys.argv[1], sys.argv[2]
shutil.rmtree(dst, ignore_errors=True); shutil.copytree(src, dst)
def rel(target, page):
    path, frag = (target.split('#', 1) + [''])[:2]
    if path == '': return target
    if path.endswith('/'): path += 'index.html'
    r = posixpath.relpath(path, posixpath.dirname('/' + page))
    return r + ('#' + frag if frag else '')
for root, _, files in os.walk(dst):
    for f in files:
        if not f.endswith('.html'): continue
        full = os.path.join(root, f); page = os.path.relpath(full, dst)
        t = open(full, encoding='utf-8').read()
        t = re.sub(r'(href|src)="(/[^"/][^"]*|/)"', lambda m: f'{m.group(1)}="{rel(m.group(2), page)}"', t)
        t = t.replace('<script src=', '<script>window.SITE_PREVIEW=1</script>\n<script src=', 1)
        t = re.sub(r'(</title>)', r'\1\n<meta name="claude:search" content="Preview of the rebuilt Verhoven Next Gen football training website. Dark and cream pages with bold purple accents, training programs, a winter program, a kit shop and application forms.">', t, 1)
        open(full, 'w', encoding='utf-8').write(t)
print('ok')
