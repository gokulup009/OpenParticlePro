from __future__ import annotations
import os
import sys
import numpy as np

# VTK's Qt render-window integration currently works through XWayland on
# Linux desktops where Qt otherwise selects its native Wayland plugin.
# Respect an explicit user choice; only select xcb as the Wayland default.
if (sys.platform.startswith("linux") and
        os.environ.get("XDG_SESSION_TYPE") == "wayland" and
        os.environ.get("DISPLAY") and
        "QT_QPA_PLATFORM" not in os.environ):
    os.environ["QT_QPA_PLATFORM"] = "xcb"

# Register VTK's OpenGL factory before constructing any render window.
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401

from PySide6 import QtGui, QtWidgets, QtCore
from vtkmodules.vtkCommonCore import vtkPoints, vtkUnsignedCharArray, vtkFloatArray
from vtkmodules.vtkCommonDataModel import vtkPolyData, vtkCellArray
from vtkmodules.vtkFiltersSources import vtkSphereSource, vtkCubeSource, vtkCylinderSource
from vtkmodules.vtkCommonTransforms import vtkTransform
from vtkmodules.vtkFiltersGeneral import vtkTransformPolyDataFilter
from vtkmodules.vtkRenderingCore import vtkActor, vtkRenderer, vtkGlyph3DMapper, vtkPolyDataMapper
from vtkmodules.vtkInteractionStyle import vtkInteractorStyleTrackballCamera
from vtkmodules.vtkRenderingAnnotation import vtkCubeAxesActor
from vtkmodules.qt.QVTKRenderWindowInteractor import QVTKRenderWindowInteractor
from vtkmodules.util.numpy_support import numpy_to_vtk

PALETTE=[(70,150,255),(240,85,85),(90,205,130),(230,185,70),(180,115,230),(70,200,200)]

class ViewerWindow(QtWidgets.QMainWindow):
    """v0.1 viewer: sphere glyphs, per-type display controls and numerical camera."""
    def __init__(self, trajectory, filename, topology=None):
        super().__init__(); self.topology=topology; self.trajectory=trajectory; self.frame_index=0; self.current_frame=trajectory.read_frame(0); self.filename=filename
        first=self.current_frame
        types=first.types if first.types is not None else np.ones(first.particle_count,dtype=int)
        self.type_settings={int(t):{"color":PALETTE[i%len(PALETTE)],"radius":0.5,"visible":True,"shape":"Sphere"} for i,t in enumerate(sorted(np.unique(types).tolist()))}
        self.setWindowTitle(f"OpenParticlePro 0.3 — {filename}"); self.resize(1280,820)
        central=QtWidgets.QWidget(); self.setCentralWidget(central); layout=QtWidgets.QHBoxLayout(central)
        self.vtk_widget=QVTKRenderWindowInteractor(central); layout.addWidget(self.vtk_widget,1)
        panel=QtWidgets.QWidget(); panel.setMinimumWidth(285); side=QtWidgets.QVBoxLayout(panel); layout.addWidget(panel)
        self.renderer=vtkRenderer(); self.renderer.SetBackground(0.075,0.085,0.11)
        self.vtk_widget.GetRenderWindow().AddRenderer(self.renderer)
        self.interactor=self.vtk_widget.GetRenderWindow().GetInteractor()
        self.interactor.SetInteractorStyle(vtkInteractorStyleTrackballCamera())
        self.vtk_widget.setFocusPolicy(QtCore.Qt.FocusPolicy.StrongFocus)
        side.addWidget(QtWidgets.QLabel("Trajectory frame"))
        self.frame_spin=QtWidgets.QSpinBox()
        self.frame_spin.setRange(0,trajectory.frame_count-1)
        self.frame_spin.valueChanged.connect(self._change_frame)
        side.addWidget(self.frame_spin)
        self.frame_slider=QtWidgets.QSlider(QtCore.Qt.Orientation.Horizontal)
        self.frame_slider.setRange(0,trajectory.frame_count-1)
        self.frame_slider.setSingleStep(1)
        self.frame_slider.setPageStep(max(1,trajectory.frame_count//100))
        self.frame_slider.setTickPosition(QtWidgets.QSlider.TickPosition.NoTicks)
        self.frame_slider.valueChanged.connect(self.frame_spin.setValue)
        self.frame_spin.valueChanged.connect(self.frame_slider.setValue)
        side.addWidget(self.frame_slider)
        playback=QtWidgets.QHBoxLayout(); self.play_button=QtWidgets.QPushButton('Play'); self.play_button.clicked.connect(self._toggle_play); playback.addWidget(self.play_button); self.pause_button=QtWidgets.QPushButton('Pause'); self.pause_button.clicked.connect(self._pause); playback.addWidget(self.pause_button); side.addLayout(playback)
        self.play_timer=QtCore.QTimer(self); self.play_timer.setInterval(100); self.play_timer.timeout.connect(self._advance_frame)
        self.frame_status=QtWidgets.QLabel(f'Frame 1 / {trajectory.frame_count}'); side.addWidget(self.frame_status)
        self.type_group=QtWidgets.QGroupBox("Particle types — display settings"); self.type_layout=QtWidgets.QVBoxLayout(self.type_group); side.addWidget(self.type_group)
        self._build_type_controls()
        self.bond_actor = None
        self.bond_checkbox = QtWidgets.QCheckBox("Show bonds")
        self.bond_checkbox.setChecked(topology is not None)
        self.bond_checkbox.setEnabled(topology is not None)
        self.bond_checkbox.toggled.connect(lambda _value: self._build_scene())
        side.addWidget(self.bond_checkbox)
        bond_row = QtWidgets.QHBoxLayout()
        bond_row.addWidget(QtWidgets.QLabel("Atom type"))
        self.bond_type_spin = QtWidgets.QSpinBox()
        self.bond_type_spin.setRange(1, 1000000)
        self.bond_type_spin.setValue(3)
        self.bond_type_spin.valueChanged.connect(lambda _value: self._build_scene())
        bond_row.addWidget(self.bond_type_spin)
        side.addLayout(bond_row)
        self.bond_filter = QtWidgets.QComboBox()
        self.bond_filter.addItems(["Both endpoints are selected type", "At least one endpoint is selected type"])
        self.bond_filter.currentIndexChanged.connect(lambda _value: self._build_scene())
        self.bond_filter.setEnabled(topology is not None)
        self.bond_type_spin.setEnabled(topology is not None)
        side.addWidget(self.bond_filter)
        if topology is None:
            side.addWidget(QtWidgets.QLabel("Load a LAMMPS data file with Atoms and Bonds sections to enable bond display."))
        side.addWidget(QtWidgets.QLabel("Camera position (X, Y, Z)")); self.camera_spins=[]
        for axis in "XYZ":
            row=QtWidgets.QHBoxLayout(); row.addWidget(QtWidgets.QLabel(axis)); spin=QtWidgets.QDoubleSpinBox(); spin.setRange(-1e12,1e12); spin.setDecimals(5); spin.setSingleStep(1.0); row.addWidget(spin); side.addLayout(row); self.camera_spins.append(spin)
        button=QtWidgets.QPushButton("Apply camera position"); button.clicked.connect(self._apply_camera); side.addWidget(button)
        reset=QtWidgets.QPushButton("Reset camera"); reset.clicked.connect(self._reset_camera); side.addWidget(reset)
        side.addWidget(QtWidgets.QLabel("Mouse: left-drag rotate · wheel zoom · middle/right-drag pan")); side.addStretch(1)
        # Initialise the interactor before creating/rendering the first scene.
        self.interactor.Initialize()
        self._build_scene(reset_camera=True, render=False)
        self._sync_camera_controls()

    def _build_type_controls(self):
        while self.type_layout.count():
            item=self.type_layout.takeAt(0)
            if item.widget(): item.widget().deleteLater()
        for typ,settings in sorted(self.type_settings.items()):
            group=QtWidgets.QGroupBox(f"Type {typ}"); row=QtWidgets.QHBoxLayout(group)
            color=QtWidgets.QPushButton("Colour"); color.setStyleSheet(f"background-color: rgb{tuple(settings['color'])};"); color.clicked.connect(lambda checked=False,t=typ:self._choose_color(t)); row.addWidget(color)
            radius=QtWidgets.QDoubleSpinBox(); radius.setRange(0.001,1e6); radius.setDecimals(4); radius.setValue(settings['radius']); radius.setPrefix("R "); radius.valueChanged.connect(lambda value,t=typ:self._set_radius(t,value)); row.addWidget(radius)
            visible=QtWidgets.QCheckBox("Show"); visible.setChecked(settings['visible']); visible.toggled.connect(lambda value,t=typ:self._set_visible(t,value)); row.addWidget(visible)
            shape=QtWidgets.QComboBox()
            shape.addItems(["Sphere", "Cube", "Cylinder", "Ellipsoid"])
            shape.setCurrentText(settings.get("shape", "Sphere"))
            shape.currentTextChanged.connect(lambda value,t=typ:self._set_shape(t,value))
            row.addWidget(shape)
            self.type_layout.addWidget(group)

    def _choose_color(self,typ):
        current=self.type_settings[typ]['color']; color=QtWidgets.QColorDialog.getColor(QtGui.QColor(*current),self,f"Colour for type {typ}")
        if color.isValid():
            self.type_settings[typ]['color']=(color.red(),color.green(),color.blue()); self._build_type_controls(); self._build_scene()

    def _set_radius(self,typ,value):
        self.type_settings[typ]['radius']=float(value); self._build_scene()

    def _set_shape(self,typ,value):
        self.type_settings[typ]["shape"]=str(value)
        self._build_scene()

    def _set_visible(self,typ,value):
        self.type_settings[typ]['visible']=bool(value); self._build_scene()

    def _build_scene(self,reset_camera=False,render=True):
        camera=self.renderer.GetActiveCamera(); old_position=camera.GetPosition(); old_focal=camera.GetFocalPoint(); old_up=camera.GetViewUp()
        self.renderer.RemoveAllViewProps(); frame=self.current_frame
        types=frame.types if frame.types is not None else np.ones(frame.particle_count,dtype=int)
        for typ in np.unique(types):
            self.type_settings.setdefault(int(typ),{"color":PALETTE[len(self.type_settings)%len(PALETTE)],"radius":0.5,"visible":True})
        # Build one glyph actor per particle type so each type can use an
        # independent source shape, colour and radius.
        for typ in np.unique(types):
            settings=self.type_settings[int(typ)]
            if not settings["visible"]:
                continue
            mask=(types==typ)
            positions=frame.positions[mask]
            if len(positions)==0:
                continue
            poly=vtkPolyData()
            points=vtkPoints()
            points.SetData(numpy_to_vtk(np.ascontiguousarray(positions),deep=True))
            poly.SetPoints(points)

            if "radius" in frame.properties:
                radii=np.asarray(frame.properties["radius"],dtype=float)[mask]
            else:
                radii=np.full(len(positions),settings["radius"],dtype=np.float32)
            if np.any(~np.isfinite(radii)) or np.any(radii<=0):
                raise ValueError("Particle radii must be finite and positive")
            radius_array=numpy_to_vtk(np.ascontiguousarray(radii,dtype=np.float32),deep=True)
            radius_array.SetName("particle_radius")
            poly.GetPointData().AddArray(radius_array)

            rgb=np.asarray(settings["color"],dtype=np.uint8)
            colors=np.tile(rgb,(len(positions),1))
            color_array=vtkUnsignedCharArray()
            color_array.SetName("particle_rgb")
            color_array.SetNumberOfComponents(3)
            color_array.SetNumberOfTuples(len(colors))
            for i,color in enumerate(colors):
                color_array.SetTypedTuple(i,color.tolist())
            poly.GetPointData().SetScalars(color_array)

            shape=settings.get("shape","Sphere")
            if shape=="Cube":
                source=vtkCubeSource()
                source.SetXLength(1.0); source.SetYLength(1.0); source.SetZLength(1.0)
            elif shape=="Cylinder":
                source=vtkCylinderSource()
                source.SetRadius(0.5); source.SetHeight(1.0); source.SetResolution(48)
                source.CappingOn()
            else:
                source=vtkSphereSource()
                source.SetRadius(1.0)
                source.SetThetaResolution(48)
                source.SetPhiResolution(32)
                if shape=="Ellipsoid":
                    transform=vtkTransform()
                    transform.Scale(1.35,0.8,0.8)
                    transformed=vtkTransformPolyDataFilter()
                    transformed.SetTransform(transform)
                    transformed.SetInputConnection(source.GetOutputPort())
                    source_output=transformed.GetOutputPort()
                else:
                    source_output=source.GetOutputPort()
            if shape in ("Cube","Cylinder"):
                source_output=source.GetOutputPort()

            glyph=vtkGlyph3DMapper()
            glyph.SetInputData(poly)
            glyph.SetSourceConnection(source_output)
            glyph.SetScaleArray("particle_radius")
            glyph.SetScaleModeToScaleByMagnitude()
            glyph.SetScalarModeToUsePointData()
            glyph.SetColorModeToDirectScalars()
            glyph.SetScalarVisibility(True)
            actor=vtkActor()
            actor.SetMapper(glyph)
            actor.GetProperty().SetInterpolationToPhong()
            actor.GetProperty().SetSpecular(0.25)
            actor.GetProperty().SetSpecularPower(20)
            actor.GetProperty().SetAmbient(0.2)
            actor.GetProperty().SetDiffuse(0.8)
            self.renderer.AddActor(actor)
        # Render topology bonds as line cells, filtering by atom type at endpoints.
        if self.topology is not None and self.bond_checkbox.isChecked():
            if frame.particle_ids is None or frame.types is None:
                raise ValueError("Bond display requires atom IDs and types in the trajectory frame")
            id_to_index = {int(atom_id): i for i, atom_id in enumerate(frame.particle_ids)}
            endpoint_indices = []
            selected_type = self.bond_type_spin.value()
            for atom_a, atom_b in self.topology.bonds:
                ia = id_to_index.get(int(atom_a)); ib = id_to_index.get(int(atom_b))
                if ia is None or ib is None:
                    continue
                a_selected = int(types[ia]) == selected_type
                b_selected = int(types[ib]) == selected_type
                keep = (a_selected and b_selected) if self.bond_filter.currentIndex() == 0 else (a_selected or b_selected)
                if keep:
                    endpoint_indices.append((ia, ib))
            if endpoint_indices:
                bond_points = vtkPoints()
                bond_points.SetData(numpy_to_vtk(np.ascontiguousarray(frame.positions), deep=True))
                bond_lines = vtkCellArray()
                for ia, ib in endpoint_indices:
                    bond_lines.InsertNextCell(2)
                    bond_lines.InsertCellPoint(int(ia))
                    bond_lines.InsertCellPoint(int(ib))
                bond_poly = vtkPolyData()
                bond_poly.SetPoints(bond_points)
                bond_poly.SetLines(bond_lines)
                bond_mapper = vtkPolyDataMapper()
                bond_mapper.SetInputData(bond_poly)
                self.bond_actor = vtkActor()
                self.bond_actor.SetMapper(bond_mapper)
                self.bond_actor.GetProperty().SetColor(0.85, 0.88, 0.95)
                self.bond_actor.GetProperty().SetLineWidth(2.0)
                self.renderer.AddActor(self.bond_actor)
            else:
                self.bond_actor = None
        if frame.cell is not None:
            frac=np.array([[0,0,0],[1,0,0],[0,1,0],[1,1,0],[0,0,1],[1,0,1],[0,1,1],[1,1,1]],float)
            corners=frame.cell.fractional_to_cartesian(frac); bounds=[corners[:,0].min(),corners[:,0].max(),corners[:,1].min(),corners[:,1].max(),corners[:,2].min(),corners[:,2].max()]
            cube=vtkCubeAxesActor(); cube.SetBounds(bounds); cube.SetCamera(self.renderer.GetActiveCamera()); cube.SetFlyModeToStaticEdges(); self.renderer.AddActor(cube)
        if reset_camera:
            self.renderer.ResetCamera()
        else:
            camera.SetPosition(old_position); camera.SetFocalPoint(old_focal); camera.SetViewUp(old_up); self.renderer.ResetCameraClippingRange()
        if render:
            self.vtk_widget.GetRenderWindow().Render()

    def _render_initial_scene(self):
        # Render only after the top-level Qt window has been shown and its
        # native child window has a valid platform surface.
        self.vtk_widget.GetRenderWindow().Render()

    def _change_frame(self,value):
        self.frame_index=value; self.current_frame=self.trajectory.read_frame(value); frame=self.current_frame
        self.frame_status.setText(f'Frame {value+1} / {self.trajectory.frame_count}')
        types=frame.types if frame.types is not None else np.ones(frame.particle_count,dtype=int)
        for typ in np.unique(types): self.type_settings.setdefault(int(typ),{"color":PALETTE[len(self.type_settings)%len(PALETTE)],"radius":0.5,"visible":True})
        self._build_type_controls(); self._build_scene()

    def _toggle_play(self):
        if self.frame_index >= self.trajectory.frame_count-1: self.frame_spin.setValue(0)
        self.play_timer.start(); self.play_button.setEnabled(False)

    def _pause(self):
        self.play_timer.stop(); self.play_button.setEnabled(True)

    def _advance_frame(self):
        next_index=self.frame_index+1
        if next_index >= self.trajectory.frame_count:
            self._pause(); return
        self.frame_spin.setValue(next_index)

    def _apply_camera(self):
        camera=self.renderer.GetActiveCamera(); p=[s.value() for s in self.camera_spins]
        camera.SetPosition(*p); camera.SetViewUp(0,0,1); self.renderer.ResetCameraClippingRange(); self.vtk_widget.GetRenderWindow().Render()

    def _sync_camera_controls(self):
        for spin,value in zip(self.camera_spins,self.renderer.GetActiveCamera().GetPosition()): spin.setValue(value)

    def _reset_camera(self):
        self.renderer.ResetCamera(); self._sync_camera_controls(); self.vtk_widget.GetRenderWindow().Render()

def run_viewer(trajectory, filename, topology=None):
    app=QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)
    window=ViewerWindow(trajectory,filename,topology)
    window.show()
    QtCore.QTimer.singleShot(0, window._render_initial_scene)
    return app.exec()
