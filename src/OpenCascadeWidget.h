#pragma once
#include <QOpenGLWidget>
#include <AIS_InteractiveContext.hxx>
#include <V3d_View.hxx>
#include <V3d_Viewer.hxx>
#include <OpenGl_GraphicDriver.hxx>
#include <Graphic3d_GraphicDriver.hxx>
#include <BRepPrimAPI_MakeBox.hxx>
#include <AIS_Shape.hxx>
#include <AIS_InteractiveObject.hxx>
#include <AIS_ViewController.hxx>
#include <OcctGlTools.h>
#include <TopoDS_Shape.hxx>
#include <QComboBox>

class AIS_ViewCube;

class OpenCascadeWidget : public QOpenGLWidget, public AIS_ViewController
{
    Q_OBJECT

public:
    OpenCascadeWidget(QWidget* parent = nullptr, QComboBox* comboBox = nullptr);
    virtual ~OpenCascadeWidget();
    Handle(V3d_Viewer) getViewer() { return viewer; }
    Handle(AIS_InteractiveContext) getContext() { return myContext; }
    void DisplayShape(std::vector<TopoDS_Shape>&);
    std::vector<TopoDS_Shape> CreateLine();
    std::vector<TopoDS_Shape> OpenBrepFile(const std::string& filePath);
    bool ExportSTEPFile(const std::vector<TopoDS_Shape>& shapes, const std::string& filename);
    //void mousePressEvent (QMouseEvent* theEvent);

protected:
    void initializeGL() override;
    void resizeGL(int width, int height) override;
    void paintGL() override;


protected: // user input events

    virtual void closeEvent(QCloseEvent* theEvent) override;
    virtual void keyPressEvent(QKeyEvent* theEvent) override;
    virtual void  mouseMoveEvent(QMouseEvent* theEvent) override;
    virtual void mouseReleaseEvent(QMouseEvent* theEvent) override;
    virtual void mousePressEvent(QMouseEvent* theEvent) override;
    virtual void wheelEvent(QWheelEvent* theEvent) override;
    

private:
    Handle(OpenGl_GraphicDriver) myGraphicDriver;
    Handle(AIS_InteractiveContext) myContext;
    Handle(V3d_Viewer) viewer;
    Handle(V3d_View)  myView;
    Handle(AIS_ViewCube)  myViewCube;
    Handle(V3d_View)     myFocusView;
    void dumpGlInfo(bool theIsBasic, bool theToPrint);
    //! Request widget paintGL() event.
    void updateView();
    QString myGlInfo;
    bool myIsCoreProfile;
    QComboBox* comboBox;
};
