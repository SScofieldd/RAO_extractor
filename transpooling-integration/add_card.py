from pathlib import Path
p=Path("templates/home.html")
s=p.read_bytes()
if b'id="animation"' in s:
    if b'id="transpooling-animation"' not in s: raise SystemExit("Existing unrelated animation section; review manually")
    raise SystemExit(0)
anchor=b'    <section class="credentials-section" id="credentials">'
assert s.count(anchor)==1
section=b'''    <section class="section-shell game-showcase" id="animation" aria-labelledby="animation-heading">
      <div class="section-heading reveal">
        <div><p class="kicker">Interactive offshore operations</p><h2 id="animation-heading">Animation</h2></div>
        <p>Explore installation sequences and offshore equipment in interactive 3D.</p>
      </div>
      <div class="game-mission-grid">
        <article class="game-mission reveal" id="transpooling-animation">
          <span class="game-mission-number">TRANSPOOLING ANIMATOR V1.4.1 &middot; INTERACTIVE 3D</span>
          <h3>Quayside-to-vessel umbilical transpooling</h3>
          <p>Operate a knuckle boom crane, open and close the tensioner, feed through curved chutes and rotate the underdeck carousel. Includes free camera, cinematic views and an optional three-song carousel playlist. Illustrative animation, not validated engineering analysis. Desktop WebGL 2 browser recommended.</p>
          <a href="{{ url_for('static', filename='transpooling/index.html') }}" target="_blank" rel="noopener">Launch animation <span aria-hidden="true">&nearr;</span></a>
        </article>
      </div>
    </section>

'''
nav=b'        <a href="#games">Games</a>'
assert s.count(nav)==1
p.write_bytes(s.replace(anchor,section+anchor).replace(nav,nav+b'\n        <a href="#animation">Animation</a>'))
