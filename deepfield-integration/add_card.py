from pathlib import Path

p = Path("templates/home.html")
raw = p.read_bytes()
marker = b'id="deepfield-game"'
if marker in raw:
    raise SystemExit("DEEPFIELD card already exists")
start = raw.index(b'id="games"')
end = raw.index(b"</section>", start)
card = b'''    <div class="game-mission-grid">
        <article class="game-mission reveal" id="deepfield-game">
          <span class="game-mission-number">DEEPFIELD V0.8 &middot; 3D OPEN WORLD</span>
          <h3>DEEPFIELD &mdash; Offshore Engineering Simulator</h3>
          <p>Explore a 4 km&sup2; subsea field, pilot a work-class ROV, navigate with sonar, operate a construction vessel and crane, and simulate pipeline and riser installation. Desktop keyboard and a WebGL 2 browser recommended. Educational physics, not validated design analysis.</p>
          <a href="{{ url_for('static', filename='deepfield/index.html') }}" target="_blank" rel="noopener">Play DEEPFIELD <span aria-hidden="true">&nearr;</span></a>
        </article>
      </div>
    '''
# Insert before the existing Games section closing tag without replacing any existing content.
p.write_bytes(raw[:end] + card + raw[end:])
