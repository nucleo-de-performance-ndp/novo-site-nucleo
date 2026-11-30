/* Home, "Pergunte à Luna": a lua do círculo vira uma Lua 3D que gira devagar.
 *
 * Não usa three.js: um único shader WebGL2 desenha a esfera pixel a pixel (sem malha), o que deixa
 * o arquivo pequeno e a borda perfeitamente redonda em qualquer tamanho. Dados reais da NASA
 * (CGI Moon Kit, svs.gsfc.nasa.gov/4720, domínio público), preparados em 2048×1024:
 *   - img/lua/albedo.webp: mosaico de cor da LRO (LROC WAC) em tons de cinza;
 *   - img/lua/relevo.webp: altimetria LOLA (16 px/grau), só o relevo de crateras e bordas
 *     (o relevo de grande escala sai), para o shader iluminar crateras perto do terminador.
 * A luz segue o modelo lunar-Lambert (McEwen), o que dá à Lua cheia a borda clara e plana de uma
 * foto de verdade, em vez da bola sombreada de um Lambert comum. O lado noturno recebe uma luz
 * cinzenta fraca da Terra (earthshine).
 *
 * As texturas só baixam quando a seção chega perto da tela; fora da tela ou com a aba escondida a
 * animação para. Com "reduzir movimento" ligado, a Lua aparece parada. Sem WebGL2 (ou se uma
 * textura falhar), a imagem original continua no lugar. Entra só na home, pelo pos_build.py.
 */
(function () {
  'use strict';
  var LUA = '67404ecea1b26402059bed8150e20b38';
  var VOLTA_S = 90;               // segundos por volta completa
  var INCLINA = -0.16;            // inclinação do eixo (rad): mostra um pouco do polo norte
  var reduz = false;
  try { reduz = matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) {}

  var VS = '#version 300 es\n' +
    'in vec2 p; out vec2 q;\n' +
    'void main(){ q = p; gl_Position = vec4(p, 0.0, 1.0); }';

  var FS = '#version 300 es\n' +
    'precision highp float;\n' +
    'in vec2 q; out vec4 cor;\n' +
    'uniform sampler2D alb, rel;\n' +
    'uniform mat3 R;        // tela -> corpo da Lua (giro + inclinação)\n' +
    'uniform vec3 sol;      // direção do Sol, no espaço da tela\n' +
    'uniform float px;      // tamanho de um pixel em unidades do raio\n' +
    'uniform float relevo;  // força do relevo\n' +
    'const float PI = 3.14159265;\n' +
    'vec3 aces(vec3 x){ return clamp((x*(2.51*x+0.03))/(x*(2.43*x+0.59)+0.14), 0.0, 1.0); }\n' +
    'void main(){\n' +
    '  float r = length(q) / 0.996;\n' +
    '  float a = clamp((1.0 - r) / px + 0.5, 0.0, 1.0);\n' +
    '  if (a <= 0.0) { cor = vec4(0.0); return; }\n' +
    '  vec2 s = q / 0.996 / max(r, 1.0);\n' +
    '  vec3 n = vec3(s, sqrt(max(0.0, 1.0 - dot(s, s))));\n' +
    '  vec3 nb = R * n, Lb = R * sol, Vb = R * vec3(0.0, 0.0, 1.0);\n' +
    '  float lat = asin(clamp(nb.y, -1.0, 1.0)), lon = atan(nb.x, nb.z);\n' +
    '  vec2 uv = vec2(lon / (2.0 * PI) + 0.5, 0.5 - lat / PI);\n' +
    // a costura do mapa (lon = ±180°) faria o mipmap pular: usa a derivada da coordenada deslocada
    '  vec2 uv2 = vec2(fract(uv.x + 0.5), uv.y);\n' +
    '  vec2 dx = dFdx(uv), dy = dFdy(uv), dx2 = dFdx(uv2), dy2 = dFdy(uv2);\n' +
    '  if (abs(dx2.x) + abs(dy2.x) < abs(dx.x) + abs(dy.x)) { dx = dx2; dy = dy2; }\n' +
    '  float al = textureGrad(alb, uv, dx, dy).r;\n' +
    // relevo: diferenças centrais com passo de ~1 texel (ou do tamanho do pixel, se for maior)
    '  float ex = max(1.0 / 2048.0, max(abs(dx.x), abs(dy.x)));\n' +
    '  float ey = max(1.0 / 1024.0, max(abs(dx.y), abs(dy.y)));\n' +
    '  float hE = textureGrad(rel, uv + vec2(ex, 0.0), dx, dy).r, hW = textureGrad(rel, uv - vec2(ex, 0.0), dx, dy).r;\n' +
    '  float hN = textureGrad(rel, uv - vec2(0.0, ey), dx, dy).r, hS = textureGrad(rel, uv + vec2(0.0, ey), dx, dy).r;\n' +
    '  float cl = max(cos(lat), 0.08);\n' +
    '  float sE = relevo * (hE - hW) / (2.0 * ex * 2.0 * PI * cl);\n' +
    '  float sN = relevo * (hN - hS) / (2.0 * ey * PI);\n' +
    '  vec3 T = vec3(cos(lon), 0.0, -sin(lon));\n' +
    '  vec3 B = vec3(-sin(lat) * sin(lon), cos(lat), -sin(lat) * cos(lon));\n' +
    '  vec3 nr = normalize(nb - sE * T - sN * B);\n' +
    // lunar-Lambert: mistura Lommel-Seeliger (borda plana) com Lambert
    '  float mu0 = dot(nr, Lb), mu = max(dot(nr, Vb), 0.02), mu0g = dot(nb, Lb);\n' +
    '  float g = acos(clamp(dot(Lb, Vb), -1.0, 1.0));\n' +
    '  float Lp = clamp(1.0 - 0.0105 * degrees(g), 0.15, 1.0);\n' +
    '  float m0 = max(mu0, 0.0);\n' +
    '  float I = 2.0 * Lp * m0 / (m0 + mu) + (1.0 - Lp) * m0;\n' +
    // terminador: o Sol tem meio grau, a passagem para a sombra é curta
    '  I *= smoothstep(-0.012, 0.03, mu0g);\n' +
    '  vec3 A = vec3(pow(al, 2.2)) * 0.82 + 0.035;\n' +
    '  vec3 tinta = vec3(1.0, 0.975, 0.94);\n' +
    '  vec3 c = A * tinta * I * 1.55;\n' +
    // luz da Terra no lado noturno (a Terra está atrás de quem olha)
    '  c += A * vec3(0.55, 0.66, 0.85) * 0.07 * pow(max(dot(nr, Vb), 0.0), 0.6) * (1.0 - smoothstep(-0.05, 0.2, mu0g) * 0.9);\n' +
    '  c = aces(c);\n' +
    '  c = pow(c, vec3(1.0 / 2.2));\n' +
    '  cor = vec4(c * a, a);\n' +
    '}';

  function shader(gl, tipo, src) {
    var s = gl.createShader(tipo);
    gl.shaderSource(s, src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
    return s;
  }

  function carregar(url) {
    return new Promise(function (ok, erro) {
      var im = new Image();
      im.decoding = 'async';
      im.onload = function () { ok(im); };
      im.onerror = erro;
      im.src = url;
    });
  }

  function textura(gl, im, unidade, aniso) {
    var t = gl.createTexture();
    gl.activeTexture(gl.TEXTURE0 + unidade);
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, gl.RED, gl.UNSIGNED_BYTE, im);
    gl.generateMipmap(gl.TEXTURE_2D);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    if (aniso) gl.texParameterf(gl.TEXTURE_2D, aniso.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(8, gl.getParameter(aniso.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
    return t;
  }

  function montar(caixa, img) {
    var cv = document.createElement('canvas');
    cv.className = 'nd-lua3d-cv';
    cv.setAttribute('aria-hidden', 'true');
    var gl = cv.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: false, powerPreference: 'low-power' });
    if (!gl) return;

    var prog = gl.createProgram();
    try {
      gl.attachShader(prog, shader(gl, gl.VERTEX_SHADER, VS));
      gl.attachShader(prog, shader(gl, gl.FRAGMENT_SHADER, FS));
    } catch (e) { return; }
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return;
    gl.useProgram(prog);

    var buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    var lp = gl.getAttribLocation(prog, 'p');
    gl.enableVertexAttribArray(lp);
    gl.vertexAttribPointer(lp, 2, gl.FLOAT, false, 0, 0);

    var u = {};
    ['alb', 'rel', 'R', 'sol', 'px', 'relevo'].forEach(function (k) { u[k] = gl.getUniformLocation(prog, k); });
    gl.uniform1i(u.alb, 0);
    gl.uniform1i(u.rel, 1);
    // Sol à esquerda e um pouco acima, levemente atrás: fase gibosa com o lado claro atrás da
    // letra "a" de "Luna" (o título passa na frente) e a sombra do lado do rosa
    var sx = -0.86, sy = 0.24, sz = 0.47, sn = Math.sqrt(sx * sx + sy * sy + sz * sz);
    gl.uniform3f(u.sol, sx / sn, sy / sn, sz / sn);
    gl.uniform1f(u.relevo, 0.0075);

    var aniso = gl.getExtension('EXT_texture_filter_anisotropic');
    Promise.all([carregar('/img/lua/albedo.webp'), carregar('/img/lua/relevo.webp')]).then(function (ims) {
      textura(gl, ims[0], 0, aniso);
      textura(gl, ims[1], 1, aniso);
      caixa.appendChild(cv);
      iniciar();
    }, function () {});

    var BASE = 2 * Math.PI / VOLTA_S;
    var ang = 0.35, vel = BASE, ultimo = 0, rodando = false, visivel = false, lado = 0;
    var arraste = null;   // { x, ang, t, v } enquanto o dedo ou o mouse seguram a Lua

    function tamanho() {
      var w = caixa.clientWidth, dpr = Math.min(window.devicePixelRatio || 1, 2);
      var n = Math.max(2, Math.round(w * dpr));
      if (n !== lado) {
        lado = n; cv.width = cv.height = n;
        gl.viewport(0, 0, n, n);
        gl.uniform1f(u.px, 2 / n);
      }
    }

    function desenhar() {
      tamanho();
      var c = Math.cos(ang), s = Math.sin(ang), ci = Math.cos(INCLINA), si = Math.sin(INCLINA);
      // R = giro em Y × inclinação em X (coluna a coluna, como o GLSL espera)
      gl.uniformMatrix3fv(u.R, false, [
        c, 0, -s,
        s * si, ci, c * si,
        s * ci, -si, c * ci
      ]);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    }

    function quadro(t) {
      if (!rodando) return;
      var dt = ultimo ? Math.min(0.1, (t - ultimo) / 1000) : 0;
      ultimo = t;
      if (!arraste) {
        // solta, a Lua mantém o embalo do arraste e volta aos poucos ao giro normal
        vel += (BASE - vel) * (1 - Math.exp(-dt * 1.4));
        ang += dt * vel;
      }
      desenhar();
      requestAnimationFrame(quadro);
    }

    function atualizar() {
      var deve = visivel && !document.hidden && !reduz;
      if (deve && !rodando) { rodando = true; ultimo = 0; requestAnimationFrame(quadro); }
      if (!deve) rodando = false;
    }

    function iniciar() {
      desenhar();
      caixa.classList.add('nd-lua3d');
      if ('IntersectionObserver' in window) {
        new IntersectionObserver(function (es) { visivel = es[0].isIntersecting; atualizar(); }).observe(caixa);
      } else { visivel = true; }
      document.addEventListener('visibilitychange', atualizar);
      window.addEventListener('resize', function () { if (!rodando) desenhar(); });
      atualizar();

      // arrastar de lado gira a Lua (a largura inteira do círculo vale meia volta)
      cv.addEventListener('pointerdown', function (e) {
        if (e.button > 0) return;
        arraste = { x: e.clientX, ang: ang, t: performance.now(), v: 0, px: e.clientX };
        try { cv.setPointerCapture(e.pointerId); } catch (err) {}
      });
      cv.addEventListener('pointermove', function (e) {
        if (!arraste) return;
        var w = cv.clientWidth || 1, agora = performance.now(), dt = (agora - arraste.t) / 1000;
        var giro = -(e.clientX - arraste.px) / w * Math.PI;
        if (dt > 0) arraste.v = arraste.v * 0.6 + (giro / dt) * 0.4;
        arraste.t = agora; arraste.px = e.clientX;
        ang = arraste.ang - (e.clientX - arraste.x) / w * Math.PI;
        if (!rodando) desenhar();
      });
      function soltar() {
        if (!arraste) return;
        if (performance.now() - arraste.t < 120) vel = Math.max(-12, Math.min(12, arraste.v));
        arraste = null;
      }
      cv.addEventListener('pointerup', soltar);
      cv.addEventListener('pointercancel', soltar);
    }

    cv.addEventListener('webglcontextlost', function (e) {
      e.preventDefault(); rodando = false; caixa.classList.remove('nd-lua3d');
    });
  }

  function achar() {
    var img = document.querySelector('img[src*="' + LUA + '"]');
    if (!img) return false;
    var caixa = img.parentNode;
    if (caixa.__ndLua) return true;
    caixa.__ndLua = true;
    if (!('IntersectionObserver' in window)) { montar(caixa, img); return true; }
    // só baixa as texturas quando a seção chega perto da tela
    var io = new IntersectionObserver(function (es) {
      if (!es[0].isIntersecting) return;
      io.disconnect();
      montar(caixa, img);
    }, { rootMargin: '600px 0px' });
    io.observe(caixa);
    return true;
  }

  // a página do canvas é montada pelo React depois do carregamento: tenta até a imagem existir
  var n = 0, t = setInterval(function () { if (achar() || ++n > 80) clearInterval(t); }, 150);
})();
