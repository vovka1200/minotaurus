"""OpenGL 3.3 preview for GTK 3 on Linux. Imported only by the GUI."""
import ctypes as ct
from array import array
import math

gl = ct.CDLL("libGL.so.1")
gl.glCreateProgram.restype = gl.glCreateShader.restype = ct.c_uint
gl.glGetString.restype = ct.c_char_p
gl.glBufferData.argtypes = [ct.c_uint, ct.c_ssize_t, ct.c_void_p, ct.c_uint]

VERTEX = """#version 330 core
layout(location=0) in vec4 block;
layout(location=1) in vec3 color;
uniform vec3 center;
uniform vec4 camera; // cos yaw, sin yaw, cos pitch, sin pitch
uniform vec3 scale;
uniform float opacity;
out vec4 tint;

const vec2 corners[6] = vec2[6](
    vec2(-1,-1), vec2(1,-1), vec2(1,1),
    vec2(-1,-1), vec2(1,1), vec2(-1,1));

void main() {
    float c = camera.x, s = camera.y, cp = camera.z, sp = camera.w;
    // Each instance is one voxel. Only its three camera-facing sides can show.
    int face = gl_VertexID / 6;
    int bit = face == 0 ? (s >= 0 ? 1 : 2) : face == 1 ? (c >= 0 ? 4 : 8) : 16;
    vec2 uv = corners[gl_VertexID % 6];
    vec3 offset = face == 0 ? vec3(sign(s), uv) :
                  face == 1 ? vec3(uv, sign(c)) : vec3(uv.x, 1, uv.y);
    vec3 p = block.xyz - center + 0.5 * offset;
    float depth = p.x*s + p.z*c;
    vec3 projected = vec3(p.x*c - p.z*s, p.y*cp - depth*sp, -depth*cp - p.y*sp);
    gl_Position = (int(block.w) & bit) == 0 ? vec4(2,2,2,1) : vec4(projected * scale, 1);
    float shade = face == 0 ? 0.64 : face == 1 ? 0.81 : 1.0;
    tint = vec4(color * shade * opacity, opacity);
}
"""
FRAGMENT = """#version 330 core
in vec4 tint;
out vec4 pixel;
void main() { pixel = tint; }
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
                          for key in ("center", "camera", "scale", "opacity")}
        self.vao = ct.c_uint()
        self.buffers = (ct.c_uint * 2)()
        gl.glGenVertexArrays(1, ct.byref(self.vao))
        gl.glGenBuffers(2, self.buffers)
        self.uploaded = [None, None]

    def close(self):
        gl.glDeleteBuffers(2, self.buffers)
        gl.glDeleteVertexArrays(1, ct.byref(self.vao))
        gl.glDeleteProgram(self.program)

    def layer(self, index, blocks, opacity):
        gl.glBindBuffer(ARRAY_BUFFER, self.buffers[index])
        # set_blocks and highlight replace their lists on every change.
        if self.uploaded[index] is not blocks:
            data = array("f")
            for x, y, z, mask, rgb in blocks:
                data.extend((x, y, z, mask, *rgb))
            gl.glBufferData(ARRAY_BUFFER, len(data)*4, data.buffer_info()[0], 0x88E4)
            self.uploaded[index] = blocks
        for location, size, offset in ((0, 4, 0), (1, 3, 16)):
            gl.glEnableVertexAttribArray(location)
            gl.glVertexAttribPointer(location, size, 0x1406, 0, 28, ct.c_void_p(offset))
            gl.glVertexAttribDivisor(location, 1)
        gl.glUniform1f(self.locations["opacity"], ct.c_float(opacity))
        gl.glDrawArraysInstanced(0x0004, 0, 18, len(blocks))

    def render(self, area, view):
        w, h = area.get_allocated_width(), area.get_allocated_height()
        factor = area.get_scale_factor()
        gl.glViewport(0, 0, w*factor, h*factor)
        gl.glDisable(0x0BE2)  # Write premultiplied alpha for GTK composition.
        gl.glEnable(0x0B71)  # Depth test
        gl.glClearColor(*([ct.c_float(0)]*4))
        gl.glClear(0x4000 | DEPTH_BUFFER)
        if view.blocks:
            gl.glUseProgram(self.program)
            gl.glBindVertexArray(self.vao)
            scale = 2 * view.scale(w, h)
            gl.glUniform3f(self.locations["center"], *map(ct.c_float, view.center))
            gl.glUniform4f(self.locations["camera"], *map(ct.c_float, (
                math.cos(view.yaw), math.sin(view.yaw), math.cos(view.pitch), math.sin(view.pitch))))
            gl.glUniform3f(self.locations["scale"], *map(ct.c_float, (
                scale/w, scale/h, 2/view.diameter)))
            self.layer(0, view.blocks, 0.32 if view.selected else 1)
            if view.selected:
                gl.glClear(DEPTH_BUFFER)
                self.layer(1, view.selected, 1)
            gl.glBindVertexArray(0)
            gl.glBindBuffer(ARRAY_BUFFER, 0)
            gl.glUseProgram(0)
        error = gl.glGetError()
        if error:
            raise RuntimeError(f"OpenGL error {error:#x}")
