from PyQt5 import QtCore, QtGui, QtOpenGL
from PyQt5.QtWidgets import *
import OpenGL.GL as gl
from OpenGL import GLU
from OpenGL.arrays import vbo
import sys
import numpy as np


class MainWindow(QMainWindow):
    def __init__(self):
        super(MainWindow, self).__init__()
        self.resize(300, 300)
        self.setWindowTitle("MainWindow")
        self.glwidget = GLWidget(self)
        self.initGUI()
        self.timer = QtCore.QTimer()
        self.timer.setInterval(20)
        self.timer.timeout.connect(self.glwidget.updateGL)
        self.timer.start()

    def initGUI(self):
        self.vbox = QVBoxLayout(self)
        self.vbox.addWidget(self.glwidget)
        self.widget = QWidget(self)
        self.widget.setLayout(self.vbox)
        self.setCentralWidget(self.widget)
        self.sliderx = QSlider(QtCore.Qt.Orientation.Horizontal)
        self.slidery = QSlider(QtCore.Qt.Orientation.Horizontal)
        self.sliderz = QSlider(QtCore.Qt.Orientation.Horizontal)
        self.sliderx.valueChanged.connect(self.glwidget.setRotX)
        self.slidery.valueChanged.connect(self.glwidget.setRotY)
        self.sliderz.valueChanged.connect(self.glwidget.setRotZ)
        self.vbox.addWidget(self.sliderx)
        self.vbox.addWidget(self.slidery)
        self.vbox.addWidget(self.sliderz)


class GLWidget(QtOpenGL.QGLWidget):
    def __init__(self, parent=None):
        self.parent = parent
        QtOpenGL.QGLWidget.__init__(self, self.parent)

    def initGeometry(self):
        self.cubeVtxArray = np.array(
            [[0.0, 0.0, 0.0],
             [1.0, 0.0, 0.0],
             [1.0, 1.0, 0.0],
             [0.0, 1.0, 0.0],
             [0.0, 0.0, 1.0],
             [1.0, 0.0, 1.0],
             [1.0, 1.0, 1.0],
             [0.0, 1.0, 1.0]])
        self.vertVBO = vbo.VBO(np.reshape(self.cubeVtxArray, (1, -1)).astype(np.float32))
        self.vertVBO.bind()
        self.cubeClrArray = np.array(
            [[0.0, 0.0, 0.0],
             [1.0, 0.0, 0.0],
             [1.0, 1.0, 0.0],
             [0.0, 1.0, 0.0],
             [0.0, 0.0, 1.0],
             [1.0, 0.0, 1.0],
             [1.0, 1.0, 1.0],
             [0.0, 1.0, 1.0]])
        self.colorVBO = vbo.VBO(np.reshape(self.cubeClrArray, (1, -1)).astype(np.float32))
        self.colorVBO.bind()
        self.cubeIdxArray = np.array(
            [0, 1, 2, 3,
             3, 2, 6, 7,
             1, 0, 4, 5,
             2, 1, 5, 6,
             0, 3, 7, 4,
             7, 6, 5, 4])

    def initializeGL(self):
        self.qglClearColor(QtGui.QColor(50, 100, 200))
        gl.glEnable(gl.GL_DEPTH_TEST)
        self.initGeometry()
        self.rotx = 0.0
        self.roty = 0.0
        self.rotz = 0.0

    def resizeGL(self, width, height):
        gl.glViewport(0, 0, width, height)
        gl.glMatrixMode(gl.GL_PROJECTION)
        gl.glLoadIdentity()
        aspect = float(width) / float(height)
        GLU.gluPerspective(45.0, aspect, 1.0, 100.0)
        gl.glMatrixMode(gl.GL_MODELVIEW)

    def paintGL(self):
        gl.glClear(gl.GL_COLOR_BUFFER_BIT | gl.GL_DEPTH_BUFFER_BIT)
        gl.glPushMatrix()
        gl.glTranslate(0.0, 0.0, -50.0)
        gl.glScale(20.0, 20.0, 20.0)
        gl.glRotate(self.rotx, 1.0, 0.0, 0.0)
        gl.glRotate(self.roty, 0.0, 1.0, 0.0)
        gl.glRotate(self.rotz, 0.0, 0.0, 1.0)
        gl.glTranslate(-0.5, -0.5, -0.5)
        gl.glEnableClientState(gl.GL_VERTEX_ARRAY)
        gl.glEnableClientState(gl.GL_COLOR_ARRAY)
        gl.glVertexPointer(3, gl.GL_FLOAT, 0, self.vertVBO)
        gl.glColorPointer(3, gl.GL_FLOAT, 0, self.colorVBO)
        gl.glDrawElements(gl.GL_QUADS, len(self.cubeIdxArray), gl.GL_UNSIGNED_INT, self.cubeIdxArray)
        gl.glDisableClientState(gl.GL_VERTEX_ARRAY)
        gl.glDisableClientState(gl.GL_COLOR_ARRAY)
        gl.glPopMatrix()

    def setRotX(self, value):
        self.rotx = value

    def setRotY(self, value):
        self.roty = value

    def setRotZ(self, value):
        self.rotz = value


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
