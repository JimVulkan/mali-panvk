#!/usr/bin/env python3
import os
import subprocess
import sys
import tempfile

def main():
    glslang, src_glsl, out_h = sys.argv[1], sys.argv[2], sys.argv[3]
    with open(src_glsl, 'r', encoding='utf-8') as f:
        src = f.read()
    src = src.replace('#version 400', '#version 450', 1)
    src += '\nvoid main() {}\n'
    with tempfile.TemporaryDirectory() as td:
        comp_path = os.path.join(td, 'float64.comp')
        spv_path = os.path.join(td, 'float64.spv')
        with open(comp_path, 'w', encoding='utf-8') as f:
            f.write(src)
        subprocess.check_call([
            glslang, '-V', '-S', 'vert', '--keep-uncalled', '--quiet', '-w',
            '-o', spv_path, comp_path,
        ])
        with open(spv_path, 'rb') as f:
            data = f.read()
    words = [int.from_bytes(data[i:i+4], 'little') for i in range(0, len(data), 4)]
    with open(out_h, 'w', encoding='utf-8') as f:
        f.write('/* Generated from float64.glsl -- do not edit. */\n')
        f.write('#pragma once\n#include <stdint.h>\n')
        f.write('static const uint32_t pan_float64_spv[] = {\n')
        for i in range(0, len(words), 8):
            chunk = ', '.join(f'0x{w:08x}u' for w in words[i:i+8])
            f.write(f'   {chunk},\n')
        f.write('};\n')

if __name__ == '__main__':
    main()
