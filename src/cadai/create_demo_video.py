"""Render a narrated-by-captions CadAI demonstration to MJPEG AVI.

Run with the CadAI environment's Python on a machine with a desktop display.
"""
import io
import math
import struct
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from PySide6.QtCore import QPoint
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QApplication
from vtkmodules.vtkRenderingCore import vtkWindowToImageFilter
from vtkmodules.util.numpy_support import vtk_to_numpy

from .app import Window
from . import geometry


def chunk(tag, data):
    return tag + struct.pack('<I', len(data)) + data + (b'\0' if len(data) % 2 else b'')


def avi_video(path, frames, width, height, fps):
    """Write a standard indexed Motion JPEG AVI using only the standard library."""
    count = len(frames)
    largest = max(map(len, frames))
    avih = struct.pack('<14I', round(1_000_000 / fps), largest * fps, 0, 0x10,
                       count, 0, 1, largest, width, height, 0, 0, 0, 0)
    strh = struct.pack('<4s4sIHHIIIIIIIIhhhh', b'vids', b'MJPG', 0, 0, 0,
                       0, 1, fps, 0, count, largest, 0xffffffff, 0, 0, 0, width, height)
    strf = struct.pack('<IiiHH4sIiiII', 40, width, height, 1, 24, b'MJPG',
                       largest, 0, 0, 0, 0)
    header = chunk(b'LIST', b'hdrl' + chunk(b'avih', avih) +
                   chunk(b'LIST', b'strl' + chunk(b'strh', strh) + chunk(b'strf', strf)))
    movie = bytearray(b'movi')
    index = bytearray()
    for frame in frames:
        offset = len(movie)
        movie.extend(chunk(b'00dc', frame))
        index.extend(struct.pack('<4sIII', b'00dc', 0x10, offset, len(frame)))
    data = b'AVI ' + header + chunk(b'LIST', movie) + chunk(b'idx1', index)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b'RIFF' + struct.pack('<I', len(data)) + data)


def capture(window, app):
    app.processEvents()
    viewer = window.viewer
    viewer.GetRenderWindow().Render()
    app.processEvents()
    pix = window.window.grab().toImage().convertToFormat(QImage.Format.Format_RGBA8888)
    image = Image.frombytes('RGBA', (pix.width(), pix.height()), bytes(pix.constBits()),
                            'raw', 'RGBA', pix.bytesPerLine()).convert('RGB')
    # VTK uses a native surface that QWidget.grab may omit on Windows.
    grabber = vtkWindowToImageFilter()
    grabber.SetInput(viewer.GetRenderWindow())
    grabber.SetInputBufferTypeToRGB()
    grabber.ReadFrontBufferOff()
    grabber.Update()
    output = grabber.GetOutput()
    w, h, _ = output.GetDimensions()
    pixels = vtk_to_numpy(output.GetPointData().GetScalars()).reshape(h, w, 3)
    view = Image.fromarray(pixels[::-1].copy())
    pos = viewer.mapTo(window.window, QPoint(0, 0))
    sx, sy = image.width / window.window.width(), image.height / window.window.height()
    view = view.resize((round(viewer.width() * sx), round(viewer.height() * sy)))
    image.paste(view, (round(pos.x() * sx), round(pos.y() * sy)))
    return image.resize((1280, 800), Image.Resampling.LANCZOS)


def font(size, bold=False):
    candidates = ['C:/Windows/Fonts/segoeuib.ttf' if bold else 'C:/Windows/Fonts/segoeui.ttf',
                  'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf']
    for name in candidates:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def caption(image, number, title, description):
    draw = ImageDraw.Draw(image, 'RGBA')
    draw.rounded_rectangle((275, 690, 1250, 777), radius=14, fill=(15, 24, 37, 238))
    draw.rounded_rectangle((291, 706, 295, 761), radius=2, fill=(93, 190, 245, 255))
    draw.text((310, 700), f'{number:02d}  {title}', font=font(24, True), fill=(235, 246, 255))
    draw.text((310, 735), description, font=font(18), fill=(180, 208, 229))


def main():
    app = QApplication.instance() or QApplication(sys.argv[:1])
    window = Window()
    window.window.resize(1250, 800)
    window.window.show()
    app.processEvents()
    window.viewer.initialize_view()
    frames = []
    fps = 8

    def scene(number, title, description, seconds=4):
        window.viewer.fit()
        camera = window.viewer.renderer.GetActiveCamera()
        for i in range(seconds * fps):
            camera.Azimuth(1.3)
            camera.OrthogonalizeViewUp()
            image = capture(window, app)
            caption(image, number, title, description)
            buffer = io.BytesIO()
            image.save(buffer, format='JPEG', quality=85, subsampling=1)
            frames.append(buffer.getvalue())

    base = window.add(geometry.block((0, 0, 0), (60, 42, 14)), 'Block')
    scene(1, 'Create a solid', 'A 60 × 42 × 14 mm base block in the 3D viewport.')
    tool = window.add(geometry.primitive('cylinder', (30, 21, -2, 8, 18)), 'Cylinder')
    scene(2, 'Add a cutting tool', 'Position a cylindrical tool through the base.')
    result = geometry.boolean(window.shapes[base], window.shapes[tool], 'subtract')
    window.set_visible(base, False)
    window.set_visible(tool, False)
    window.add(result, 'Subtract')
    scene(3, 'Subtract the tool', 'The Boolean result has a through-hole. Inputs remain in the browser.', 5)
    window.window.close()
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('videos/cadai-demo.avi')
    avi_video(output, frames, 1280, 800, fps)
    print(f'Created {output.resolve()} ({len(frames) / fps:g} seconds)')


if __name__ == '__main__':
    main()
