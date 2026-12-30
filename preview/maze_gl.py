"""OpenGL 3.3 preview for GTK 3 on Linux. Imported only by the GUI."""
import ctypes as ct
from array import array
import math

from .maze_preview import SPRITES, TEXELS, TEXTURES, texture_detail

gl = ct.CDLL("libGL.so.1")
gl.glCreateProgram.restype = gl.glCreateShader.restype = ct.c_uint
gl.glGetString.restype = ct.c_char_p
gl.glBufferData.argtypes = [ct.c_uint, ct.c_ssize_t, ct.c_void_p, ct.c_uint]

VERTEX = """#version 330 core
layout(location=0) in vec4 block;
layout(location=1) in vec4 color;
layout(location=2) in float tile;
uniform int firstPlant;
uniform vec3 center;
uniform vec4 camera; // cos yaw, sin yaw, cos pitch, sin pitch
uniform vec3 scale;
uniform float opacity;
out vec4 tint;
out vec2 texcoord;
flat out int kind;

const vec2 corners[6] = vec2[6](
    vec2(-1,-1), vec2(1,-1), vec2(1,1),
    vec2(-1,-1), vec2(1,1), vec2(-1,1));

void main() {
    float c = camera.x, s = camera.y, cp = camera.z, sp = camera.w;
    // Each instance is one voxel. Only its three camera-facing sides can show.
    int face = gl_VertexID / 6;
    int bit = face == 0 ? (s >= 0 ? 1 : 2) : face == 1 ? (c >= 0 ? 4 : 8) : (sp >= 0 ? 16 : 32);
    vec2 uv = corners[gl_VertexID % 6];
    vec3 offset = face == 0 ? vec3(sign(s), uv) :
                  face == 1 ? vec3(uv, sign(c)) : vec3(uv.x, sp >= 0 ? 1.0 : -1.0, uv.y);
    kind = int(tile);
    int part = (int(block.w) >> 6) - 1;
    vec3 local = offset;
    float localUp = sp;
    bool tilted = (int(block.w) & (1 << 23)) != 0;
    if ((int(block.w) & (1 << 21)) != 0) {
        // Furniture dimensions in sixteenths, packed by interior.box.
        ivec3 sizes = (ivec3(int(block.w)) >> ivec3(6,11,16)) & ivec3(31);
        offset *= (vec3(sizes) + 1.0) / 16.0;
        if (tilted) {
            // Same local basis as interior.torch_axes, ordered S, W, N, E.
            const vec2 dirs[4] = vec2[4](vec2(0,1), vec2(-1,0), vec2(0,-1), vec2(1,0));
            vec2 d = dirs[int(block.w) & 3];
            const float a = radians(22.5);
            mat3 axes = mat3(vec3(d.y, 0, -d.x),
                             vec3(d.x*sin(a), cos(a), d.y*sin(a)),
                             vec3(d.x*cos(a), -sin(a), d.y*cos(a)));
            vec3 eye = transpose(axes) * vec3(s*cp, sp, c*cp);
            localUp = eye.y;
            int axis = face == 0 ? 0 : face == 1 ? 2 : 1;
            offset[axis] = sign(eye[axis]) * (float(sizes[axis])+1.0) / 16.0;
            offset = axes * offset;
        }
        local = offset + 2.0 * (block.xyz - round(block.xyz));
    } else if (part >= 0) {
        offset *= 0.5;
        local = offset + vec3(part & 1, (part >> 1) & 1, (part >> 2) & 1) - 0.5;
    }
    texcoord = face == 0 ? local.zy : face == 1 ? local.xy : local.xz;
    bool plant = kind >= firstPlant;
    if (plant) {
        offset = vec3(0.9*uv.x, uv.y, (face == 0 ? 0.9 : -0.9)*uv.x);
        texcoord = uv;
        bit = face == 2 ? 0 : 1;
    }
    texcoord = 0.5 * (texcoord + 1.0);
    vec3 p = block.xyz - center + 0.5 * offset;
    float depth = p.x*s + p.z*c;
    vec3 projected = vec3(p.x*c - p.z*s, p.y*cp - depth*sp, -depth*cp - p.y*sp);
    gl_Position = !tilted && (int(block.w) & bit) == 0 ? vec4(2,2,2,1) : vec4(projected * scale, 1);
    float shade = plant ? 1.0 : face == 0 ? 0.64 : face == 1 ? 0.81 : (localUp >= 0 ? 1.0 : 0.55);
    if ((int(block.w) & (1 << 22)) != 0) shade = 1.0; // Emissive parts
    float alpha = color.a * opacity;
    tint = vec4(color.rgb * shade * alpha, alpha);
}
"""
FRAGMENT = """#version 330 core
in vec4 tint;
in vec2 texcoord;
flat in int kind;
uniform sampler2D tiles;
uniform float detail;
uniform vec4 stroke;
uniform int firstPlant;
out vec4 pixel;
void main() {
    if (stroke.a > 0.0) {
        pixel = vec4(stroke.rgb * stroke.a, stroke.a);
        return;
    }
    pixel = tint;
    if (kind != 0) {
        ivec2 pos = clamp(ivec2(texcoord * 16.0), 0, 15);
        pos.y += kind * 16;
        vec4 sampleColor = texelFetch(tiles, pos, 0);
        if (sampleColor.a < 0.5) discard;
        if (kind >= firstPlant) {
            pixel.rgb *= sampleColor.rgb;
            return;
        }
        vec3 light = sampleColor.rgb * (255.0 / 128.0);
        pixel.rgb = min(vec3(tint.a), tint.rgb * mix(vec3(1.0), light, detail));
    }
}
"""

ARRAY_BUFFER = 0x8892
DEPTH_BUFFER = 0x0100


def check(status_fn, log_fn, handle, flag):
    ok = ct.c_int()
    status_fn(handle, flag, ct.byref(ok))
    if not ok.value:
        log = ct.create_string_buffer(2048)
        log_fn(handle, len(log), None, log)
        raise RuntimeError(log.value.decode(errors="replace"))


def program():
    handle = gl.glCreateProgram()
    try:
        for kind, source in ((0x8B31, VERTEX), (0x8B30, FRAGMENT)):
            shader = gl.glCreateShader(kind)
            try:
                gl.glShaderSource(shader, 1, ct.byref(ct.c_char_p(source.encode())), None)
                gl.glCompileShader(shader)
                check(gl.glGetShaderiv, gl.glGetShaderInfoLog, shader, 0x8B81)
                gl.glAttachShader(handle, shader)
            finally:
                gl.glDeleteShader(shader)
        gl.glLinkProgram(handle)
        check(gl.glGetProgramiv, gl.glGetProgramInfoLog, handle, 0x8B82)
        return handle
    except Exception:
        gl.glDeleteProgram(handle)
        raise


class Renderer:
    def __init__(self):
        self.program = program()
        self.locations = {key: gl.glGetUniformLocation(self.program, key.encode())
                          for key in ("center", "camera", "scale", "opacity", "detail", "tiles", "firstPlant", "stroke")}
        self.tiles = ct.c_uint()
        gl.glGenTextures(1, ct.byref(self.tiles))
        gl.glActiveTexture(0x84C0)
        gl.glBindTexture(0x0DE1, self.tiles)
        gl.glTexParameteri(0x0DE1, 0x2801, 0x2600)  # Nearest, no mipmaps
        atlas = bytes(c for tile in TEXELS for r, g, b in tile for c in (r, g, b, 255 if r else 0))
        atlas += b"".join(SPRITES.values())
        gl.glTexImage2D(0x0DE1, 0, 0x8058, 16, 16*(len(TEXTURES)+len(SPRITES)), 0,
                        0x1908, 0x1401, ct.c_char_p(atlas))
        gl.glBindTexture(0x0DE1, 0)
        self.vao = ct.c_uint()
        # Exterior, focused floor, selection, translucent foundations, editor background,
        # visible mobs, occluded mobs and objects, selected mob.
        self.buffers = (ct.c_uint * 8)()
        gl.glGenVertexArrays(1, ct.byref(self.vao))
        gl.glGenBuffers(len(self.buffers), self.buffers)
        self.uploaded = [None] * len(self.buffers)
        self.exterior = None
        self.fade_angles = None

    def close(self):
        gl.glDeleteTextures(1, ct.byref(self.tiles))
        gl.glDeleteBuffers(len(self.buffers), self.buffers)
        gl.glDeleteVertexArrays(1, ct.byref(self.vao))
        gl.glDeleteProgram(self.program)

    def layer(self, index, blocks, opacity):
        gl.glBindBuffer(ARRAY_BUFFER, self.buffers[index])
        # set_blocks and highlight replace their lists on every change.
        if self.uploaded[index] is not blocks:
            data = array("f")
            for x, y, z, mask, rgb, texture in blocks:
                data.extend((x, y, z, mask, *rgb[:3], rgb[3] if len(rgb) == 4 else 1, texture))
            gl.glBufferData(ARRAY_BUFFER, len(data)*4, data.buffer_info()[0], 0x88E4)
            self.uploaded[index] = blocks
        for location, size, offset in ((0, 4, 0), (1, 4, 16), (2, 1, 32)):
            gl.glEnableVertexAttribArray(location)
            gl.glVertexAttribPointer(location, size, 0x1406, 0, 36, ct.c_void_p(offset))
            gl.glVertexAttribDivisor(location, 1)
        gl.glUniform1f(self.locations["opacity"], ct.c_float(opacity))
        gl.glDrawArraysInstanced(0x0004, 0, 18, len(blocks))

    def draw_exterior(self, blocks, opacity, yaw, pitch):
        # Only the exterior contains translucent foundation blocks. Keep the
        # opaque geometry on the GPU while the camera rotates.
        if self.exterior is not blocks:
            self.exterior = blocks
            self.fading = [block for block in blocks if len(block[4]) == 4]
            self.solid = [block for block in blocks if len(block[4]) == 3] if self.fading else blocks
            self.fade_angles = None
            self.uploaded[3] = None
        self.layer(0, self.solid, opacity)
        if not self.fading:
            return
        if self.fade_angles != (yaw, pitch):
            self.fade_angles = yaw, pitch
            dx = math.sin(yaw) * math.cos(pitch)
            dy = math.sin(pitch)
            dz = math.cos(yaw) * math.cos(pitch)
            self.fading.sort(key=lambda b: b[0]*dx + b[1]*dy + b[2]*dz)
            self.uploaded[3] = None
        # The shader outputs premultiplied colors. Blend back to front,
        # testing against the opaque geometry without obscuring other layers.
        gl.glEnable(0x0BE2)  # GL_BLEND
        gl.glBlendFunc(1, 0x0303)  # GL_ONE, GL_ONE_MINUS_SRC_ALPHA
        gl.glDepthMask(0)
        try:
            self.layer(3, self.fading, opacity)
        finally:
            gl.glDepthMask(1)
            gl.glDisable(0x0BE2)

    def draw_outlines(self, view, width, height, factor):
        # Reuse the finished scene's depth buffer as a silhouette mask. With
        # constant depth and GL_LESS, each pixel is written only once. Draw
        # the original shapes invisibly, then the inner and outer rings.
        gl.glEnable(0x0BE2)
        gl.glBlendFunc(1, 0x0303)
        gl.glDepthRange(ct.c_double(.5), ct.c_double(.5))
        stroke = self.locations["stroke"]
        try:
            for index, blocks in enumerate(view.outline_blocks(), 5):
                if not blocks:
                    continue
                gl.glClear(DEPTH_BUFFER)
                gl.glViewport(0, 0, width, height)
                gl.glUniform4f(stroke, *map(ct.c_float, (1, 1, 1, 1)))
                gl.glColorMask(0, 0, 0, 0)
                self.layer(index, blocks, 1)
                gl.glColorMask(1, 1, 1, 1)
                rings = (((4, 2, (1, 1, 1, 1)), (5, 4, (0, 0, 0, .32))) if index == 7 else
                         ((2, 1, (1, .97, .80, .96)), (4, 3, (0, 0, 0, .45))))
                for r, d, color in rings:
                    if index == 5:
                        color = (*color[:3], color[3]*.45)
                    gl.glUniform4f(stroke, *map(ct.c_float, color))
                    for dx, dy in ((r, 0), (0, r), (-r, 0), (0, -r),
                                   (d, d), (-d, d), (-d, -d), (d, -d)):
                        gl.glViewport(dx*factor, dy*factor, width, height)
                        gl.glDrawArraysInstanced(0x0004, 0, 18, len(blocks))
        finally:
            gl.glColorMask(1, 1, 1, 1)
            gl.glUniform4f(stroke, *map(ct.c_float, (0, 0, 0, 0)))
            gl.glViewport(0, 0, width, height)
            gl.glDepthRange(ct.c_double(0), ct.c_double(1))
            gl.glDisable(0x0BE2)

    def render(self, area, view):
        w, h = area.get_allocated_width(), area.get_allocated_height()
        factor = area.get_scale_factor()
        gl.glViewport(0, 0, w*factor, h*factor)
        gl.glDisable(0x0BE2)  # Write premultiplied alpha for GTK composition.
        gl.glEnable(0x0B71)  # Depth test
        gl.glClearColor(*([ct.c_float(0)]*4))
        gl.glClear(0x4000)
        if view.blocks or view.focus:
            gl.glUseProgram(self.program)
            gl.glBindVertexArray(self.vao)
            scale = 2 * view.scale(w, h)
            gl.glUniform3f(self.locations["center"], *map(ct.c_float, view.pivot))
            gl.glUniform4f(self.locations["camera"], *map(ct.c_float, (
                math.cos(view.yaw), math.sin(view.yaw), math.cos(view.pitch), math.sin(view.pitch))))
            # Keep the entire model inside the depth range when orbiting off-centre.
            depth_radius = view.diameter/2 + math.dist(view.pivot, view.center)
            if view.background_radius:
                depth_radius = max(depth_radius, view.background_radius + math.hypot(*view.pivot))
            gl.glUniform3f(self.locations["scale"], *map(ct.c_float, (
                scale/w, scale/h, 1/depth_radius)))
            gl.glActiveTexture(0x84C0)
            gl.glBindTexture(0x0DE1, self.tiles)
            gl.glUniform1i(self.locations["tiles"], 0)
            gl.glUniform1i(self.locations["firstPlant"], len(TEXTURES))
            gl.glUniform1f(self.locations["detail"], ct.c_float(texture_detail(scale/2)))
            for index, blocks, opacity in view.render_layers():
                # The editable floor must also cover background floors nearer the camera.
                gl.glClear(DEPTH_BUFFER)
                if index:
                    self.layer(index, blocks, opacity)
                else:
                    self.draw_exterior(blocks, opacity, view.yaw, view.pitch)
            if view.inside and view.monsters and view.floors:
                self.draw_outlines(view, w*factor, h*factor, factor)
            gl.glBindTexture(0x0DE1, 0)
            gl.glBindVertexArray(0)
            gl.glBindBuffer(ARRAY_BUFFER, 0)
            gl.glUseProgram(0)
        error = gl.glGetError()
        if error:
            raise RuntimeError(f"OpenGL error {error:#x}")
