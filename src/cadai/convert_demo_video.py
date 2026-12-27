"""Convert the CadAI MJPEG demo to H.264 MP4 using Qt Multimedia."""
import sys
from pathlib import Path

from PySide6.QtCore import QCoreApplication, QSize, QTimer, QUrl
from PySide6.QtGui import QImage
from PySide6.QtMultimedia import (QMediaCaptureSession, QMediaFormat, QMediaRecorder,
                                 QVideoFrame, QVideoFrameFormat, QVideoFrameInput)


def main():
    source, target = map(Path, sys.argv[1:3])
    data = source.read_bytes()
    frames = []
    offset = 0
    while True:
        offset = data.find(b'\xff\xd8', offset)
        if offset < 0:
            break
        end = data.find(b'\xff\xd9', offset) + 2
        if end < 2:
            raise ValueError('Incomplete JPEG frame')
        frames.append(data[offset:end])
        offset = end
    if not frames:
        raise ValueError('No JPEG frames found')
    app = QCoreApplication([])
    session = QMediaCaptureSession()
    first = QImage.fromData(frames[0], 'JPEG').convertToFormat(QImage.Format.Format_RGB32)
    fmt = QVideoFrameFormat(QSize(first.width(), first.height()),
                           QVideoFrameFormat.pixelFormatFromImageFormat(first.format()))
    video = QVideoFrameInput(fmt)
    recorder = QMediaRecorder()
    session.setVideoFrameInput(video)
    session.setRecorder(recorder)
    media = QMediaFormat(QMediaFormat.FileFormat.MPEG4)
    media.setVideoCodec(QMediaFormat.VideoCodec.H264)
    recorder.setMediaFormat(media)
    recorder.setVideoResolution(first.size())
    recorder.setVideoFrameRate(8)
    recorder.setVideoBitRate(3_000_000)
    recorder.setOutputLocation(QUrl.fromLocalFile(str(target.resolve())))
    state = {'index': 0, 'error': False}

    def send():
        i = state['index']
        if i >= len(frames):
            recorder.stop()
            return
        image = QImage.fromData(frames[i], 'JPEG').convertToFormat(QImage.Format.Format_RGB32)
        frame = QVideoFrame(image)
        frame.setStartTime(i * 125000)
        frame.setEndTime((i + 1) * 125000)
        if video.sendVideoFrame(frame):
            state['index'] += 1

    def error(*args):
        print('Encoding error:', recorder.errorString(), flush=True)
        state['error'] = True
        app.quit()

    def changed(value):
        if value == QMediaRecorder.RecorderState.StoppedState:
            app.quit()

    video.readyToSendVideoFrame.connect(send)
    recorder.errorOccurred.connect(error)
    recorder.recorderStateChanged.connect(changed)
    QTimer.singleShot(60000, app.quit)
    recorder.record()
    app.exec()
    print('Frames sent:', state['index'], '/', len(frames), flush=True)
    if state['error'] or state['index'] != len(frames) or not target.exists():
        raise SystemExit(1)


if __name__ == '__main__':
    main()
