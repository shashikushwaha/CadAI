#include <windows.h>

#include <OpenGl_Context.hxx>
#include "OpenCascadeWidget.h"
#include <Aspect_DisplayConnection.hxx>
#include <Aspect_NeutralWindow.hxx>
#include <QMouseEvent>
#include <AIS_ViewCube.hxx>
#include <QApplication>
#include <OpenGl_FrameBuffer.hxx>
#include <QMessageBox>
#include <BRepBuilderAPI_MakeEdge.hxx>
#include <Geom_Line.hxx>
#include <BRepTools.hxx>
#include <STEPControl_Writer.hxx>
#include <TopExp_Explorer.hxx>
#include <TopoDS.hxx>
#include <GProp_GProps.hxx>
#include <StdSelect_BRepOwner.hxx>
#include <SelectMgr_ViewerSelector.hxx>

namespace
{
    //! Map Qt buttons bitmask to virtual keys.
    Aspect_VKeyMouse qtMouseButtons2VKeys(Qt::MouseButtons theButtons)
    {
        Aspect_VKeyMouse aButtons = Aspect_VKeyMouse_NONE;
        if ((theButtons & Qt::LeftButton) != 0)
        {
            aButtons |= Aspect_VKeyMouse_LeftButton;
        }
        if ((theButtons & Qt::MiddleButton) != 0)
        {
            aButtons |= Aspect_VKeyMouse_MiddleButton;
        }
        if ((theButtons & Qt::RightButton) != 0)
        {
            aButtons |= Aspect_VKeyMouse_RightButton;
        }
        return aButtons;
    }

    //! Map Qt mouse modifiers bitmask to virtual keys.
    Aspect_VKeyFlags qtMouseModifiers2VKeys(Qt::KeyboardModifiers theModifiers)
    {
        Aspect_VKeyFlags aFlags = Aspect_VKeyFlags_NONE;
        if ((theModifiers & Qt::ShiftModifier) != 0)
        {
            aFlags |= Aspect_VKeyFlags_SHIFT;
        }
        if ((theModifiers & Qt::ControlModifier) != 0)
        {
            aFlags |= Aspect_VKeyFlags_CTRL;
        }
        if ((theModifiers & Qt::AltModifier) != 0)
        {
            aFlags |= Aspect_VKeyFlags_ALT;
        }
        return aFlags;
    }

    //! Map Qt key to virtual key.
    Aspect_VKey qtKey2VKey(int theKey)
    {
        switch (theKey)
        {
        case 1060: // ru
        case Qt::Key_A: return Aspect_VKey_A;
        case 1048: // ru
        case Qt::Key_B: return Aspect_VKey_B;
        case 1057: // ru
        case Qt::Key_C: return Aspect_VKey_C;
        case 1042: // ru
        case Qt::Key_D: return Aspect_VKey_D;
        case 1059: // ru
        case Qt::Key_E: return Aspect_VKey_E;
        case 1040: // ru
        case Qt::Key_F: return Aspect_VKey_F;
        case Qt::Key_G: return Aspect_VKey_G;
        case Qt::Key_H: return Aspect_VKey_H;
        case Qt::Key_I: return Aspect_VKey_I;
        case Qt::Key_J: return Aspect_VKey_J;
        case Qt::Key_K: return Aspect_VKey_K;
        case 1044: // ru
        case Qt::Key_L: return Aspect_VKey_L;
        case Qt::Key_M: return Aspect_VKey_M;
        case Qt::Key_N: return Aspect_VKey_N;
        case Qt::Key_O: return Aspect_VKey_O;
        case Qt::Key_P: return Aspect_VKey_P;
        case 1049: // ru
        case Qt::Key_Q: return Aspect_VKey_Q;
        case 1050: // ru
        case Qt::Key_R: return Aspect_VKey_R;
        case 1067: // ru
        case Qt::Key_S: return Aspect_VKey_S;
        case 1045: // ru
        case Qt::Key_T: return Aspect_VKey_T;
        case Qt::Key_U: return Aspect_VKey_U;
        case 1052: // ru
        case Qt::Key_V: return Aspect_VKey_V;
        case 1062: // ru
        case Qt::Key_W: return Aspect_VKey_W;
        case 1063: // ru
        case Qt::Key_X: return Aspect_VKey_X;
        case Qt::Key_Y: return Aspect_VKey_Y;
        case 1071: // ru
        case Qt::Key_Z: return Aspect_VKey_Z;
            //
        case Qt::Key_0: return Aspect_VKey_0;
        case Qt::Key_1: return Aspect_VKey_1;
        case Qt::Key_2: return Aspect_VKey_2;
        case Qt::Key_3: return Aspect_VKey_3;
        case Qt::Key_4: return Aspect_VKey_4;
        case Qt::Key_5: return Aspect_VKey_5;
        case Qt::Key_6: return Aspect_VKey_6;
        case Qt::Key_7: return Aspect_VKey_7;
        case Qt::Key_8: return Aspect_VKey_8;
        case Qt::Key_9: return Aspect_VKey_9;
            //
        case Qt::Key_F1:        return Aspect_VKey_F1;
        case Qt::Key_F2:        return Aspect_VKey_F2;
        case Qt::Key_F3:        return Aspect_VKey_F3;
        case Qt::Key_F4:        return Aspect_VKey_F4;
        case Qt::Key_F5:        return Aspect_VKey_F5;
        case Qt::Key_F6:        return Aspect_VKey_F6;
        case Qt::Key_F7:        return Aspect_VKey_F7;
        case Qt::Key_F8:        return Aspect_VKey_F8;
        case Qt::Key_F9:        return Aspect_VKey_F9;
        case Qt::Key_F10:       return Aspect_VKey_F10;
        case Qt::Key_F11:       return Aspect_VKey_F11;
        case Qt::Key_F12:       return Aspect_VKey_F12;
            //
        case Qt::Key_Up:        return Aspect_VKey_Up;
        case Qt::Key_Left:      return Aspect_VKey_Left;
        case Qt::Key_Right:     return Aspect_VKey_Right;
        case Qt::Key_Down:      return Aspect_VKey_Down;
        case Qt::Key_Plus:      return Aspect_VKey_Plus;
        case Qt::Key_Minus:     return Aspect_VKey_Minus;
        case Qt::Key_Equal:     return Aspect_VKey_Equal;
        case Qt::Key_PageDown:  return Aspect_VKey_PageDown;
        case Qt::Key_PageUp:    return Aspect_VKey_PageUp;
        case Qt::Key_Home:      return Aspect_VKey_Home;
        case Qt::Key_End:       return Aspect_VKey_End;
        case Qt::Key_Escape:    return Aspect_VKey_Escape;
        case Qt::Key_Back:      return Aspect_VKey_Back;
        case Qt::Key_Enter:     return Aspect_VKey_Enter;
        case Qt::Key_Backspace: return Aspect_VKey_Backspace;
        case Qt::Key_Space:     return Aspect_VKey_Space;
        case Qt::Key_Delete:    return Aspect_VKey_Delete;
        case Qt::Key_Tab:       return Aspect_VKey_Tab;
        case 1025:
        case Qt::Key_QuoteLeft: return Aspect_VKey_Tilde;
            //
        case Qt::Key_Shift:     return Aspect_VKey_Shift;
        case Qt::Key_Control:   return Aspect_VKey_Control;
        case Qt::Key_Alt:       return Aspect_VKey_Alt;
        case Qt::Key_Menu:      return Aspect_VKey_Menu;
        case Qt::Key_Meta:      return Aspect_VKey_Meta;
        default:                return Aspect_VKey_UNKNOWN;
        }
    }
}

//! OpenGL FBO subclass for wrapping FBO created by Qt using GL_RGBA8 texture format instead of GL_SRGB8_ALPHA8.
//! This FBO is set to OpenGl_Context::SetDefaultFrameBuffer() as a final target.
//! Subclass calls OpenGl_Context::SetFrameBufferSRGB() with sRGB=false flag,
//! which asks OCCT to disable GL_FRAMEBUFFER_SRGB and apply sRGB gamma correction manually.
class OcctQtFrameBuffer : public OpenGl_FrameBuffer
{
    DEFINE_STANDARD_RTTI_INLINE(OcctQtFrameBuffer, OpenGl_FrameBuffer)
public:
    //! Empty constructor.
    OcctQtFrameBuffer() {}

    //! Make this FBO active in context.
    virtual void BindBuffer(const Handle(OpenGl_Context)& theGlCtx) override
    {
        OpenGl_FrameBuffer::BindBuffer(theGlCtx);
        theGlCtx->SetFrameBufferSRGB(true, false);
    }

    //! Make this FBO as drawing target in context.
    virtual void BindDrawBuffer(const Handle(OpenGl_Context)& theGlCtx) override
    {
        OpenGl_FrameBuffer::BindDrawBuffer(theGlCtx);
        theGlCtx->SetFrameBufferSRGB(true, false);
    }

    //! Make this FBO as reading source in context.
    virtual void BindReadBuffer(const Handle(OpenGl_Context)& theGlCtx) override
    {
        OpenGl_FrameBuffer::BindReadBuffer(theGlCtx);
    }
};


OpenCascadeWidget::OpenCascadeWidget(QWidget* parent, QComboBox* comboBox)
    : QOpenGLWidget(parent),
      myIsCoreProfile(true),
    comboBox(comboBox) {
    Handle(Aspect_DisplayConnection) displayConnection = new Aspect_DisplayConnection();
    Handle(OpenGl_GraphicDriver) graphicDriver = new OpenGl_GraphicDriver(displayConnection);
    // lets QOpenGLWidget to manage buffer swap
    graphicDriver->ChangeOptions().buffersNoSwap = true;
    // don't write into alpha channel
    graphicDriver->ChangeOptions().buffersOpaqueAlpha = true;
    // offscreen FBOs should be always used
    graphicDriver->ChangeOptions().useSystemBuffer = false;

    // create viewer
    viewer = new V3d_Viewer(graphicDriver);
    viewer->SetDefaultBackgroundColor(Quantity_NOC_BLUE4);
    viewer->SetDefaultLights();
    viewer->SetLightOn();
    //viewer->ActivateGrid(Aspect_GT_Rectangular, Aspect_GDM_Lines);
  
    // create AIS context
    myContext = new AIS_InteractiveContext(viewer);
    myViewCube = new AIS_ViewCube();
    myViewCube->SetSize(100);
    myViewCube->SetViewAnimation(myViewAnimation);
    myViewCube->SetFixedAnimationLoop(false);
    myViewCube->SetAutoStartAnimation(true);
    myViewCube->TransformPersistence()->SetOffset2d(Graphic3d_Vec2i(100, 150));  

    // note - window will be created later within initializeGL() callback!
    myView = viewer->CreateView();
    myView->SetImmediateUpdate(false);
    myView->ChangeRenderingParams().ToShowStats = true;
    myView->ChangeRenderingParams().CollectedStats = (Graphic3d_RenderingParams::PerfCounters)
        (Graphic3d_RenderingParams::PerfCounters_FrameRate
            | Graphic3d_RenderingParams::PerfCounters_Triangles);
    
    // Qt widget setup
    setMouseTracking(true);
    setBackgroundRole(QPalette::NoRole); // or NoBackground
    setFocusPolicy(Qt::StrongFocus); // set focus policy to threat QContextMenuEvent from keyboard
    setUpdatesEnabled(true);
    setUpdateBehavior(QOpenGLWidget::NoPartialUpdate);

    // OpenGL setup managed by Qt
    QSurfaceFormat aGlFormat;
    aGlFormat.setDepthBufferSize(24);
    aGlFormat.setStencilBufferSize(8);
    //aGlFormat.setOption (QSurfaceFormat::DebugContext, true);
    graphicDriver->ChangeOptions().contextDebug = aGlFormat.testOption(QSurfaceFormat::DebugContext);
    //aGlFormat.setOption (QSurfaceFormat::DeprecatedFunctions, true);
    if (myIsCoreProfile)
    {
        aGlFormat.setVersion(4, 5);
    }
    aGlFormat.setProfile(myIsCoreProfile ? QSurfaceFormat::CoreProfile : QSurfaceFormat::CompatibilityProfile);
    setFormat(aGlFormat);
    QCoreApplication::setAttribute(Qt::AA_UseDesktopOpenGL);
}

OpenCascadeWidget::~OpenCascadeWidget() {
    // hold on X11 display connection till making another connection active by glXMakeCurrent()
 // to workaround sudden crash in QOpenGLWidget destructor
    Handle(Aspect_DisplayConnection) aDisp = viewer->Driver()->GetDisplayConnection();

    // release OCCT viewer
    myContext->RemoveAll(false);
    myContext.Nullify();
    myView->Remove();
    myView.Nullify();
    viewer.Nullify();

    // make active OpenGL context created by Qt
    makeCurrent();
    aDisp.Nullify();
}
void OpenCascadeWidget::initializeGL() {

    const QRect aRect = rect();
    const Graphic3d_Vec2i aViewSize(aRect.right() - aRect.left(), aRect.bottom() - aRect.top());

    Aspect_Drawable aNativeWin = (Aspect_Drawable)winId();
    HDC   aWglDevCtx = wglGetCurrentDC();
    HWND  aWglWin = WindowFromDC(aWglDevCtx);
    aNativeWin = (Aspect_Drawable)aWglWin;

    Handle(OpenGl_Context) aGlCtx = new OpenGl_Context();
    if (!aGlCtx->Init(myIsCoreProfile))
    {
        Message::SendFail() << "Error: OpenGl_Context is unable to wrap OpenGL context";
        QMessageBox::critical(0, "Failure", "OpenGl_Context is unable to wrap OpenGL context");
        QApplication::exit(1);
        return;
    }

    Handle(Aspect_NeutralWindow) aWindow = Handle(Aspect_NeutralWindow)::DownCast(myView->Window());
    if (!aWindow.IsNull())
    {
        aWindow->SetNativeHandle(aNativeWin);
        aWindow->SetSize(aViewSize.x(), aViewSize.y());
        myView->SetWindow(aWindow, aGlCtx->RenderingContext());
        dumpGlInfo(true, true);
    }
    else
    {
        aWindow = new Aspect_NeutralWindow();
        aWindow->SetVirtual(true);
        aWindow->SetNativeHandle(aNativeWin);
        aWindow->SetSize(aViewSize.x(), aViewSize.y());
        myView->SetWindow(aWindow, aGlCtx->RenderingContext());
        dumpGlInfo(true, true);
        myContext->Display(myViewCube, 0, 0, false);
        
    }

    // dummy shape for testing
    //TopoDS_Shape aBox = BRepPrimAPI_MakeBox(100.0, 50.0, 90.0).Shape();
    //Handle(AIS_Shape) aShape = new AIS_Shape(aBox);
    //myContext->Display(aShape, AIS_Shaded, 0, false);
}


void OpenCascadeWidget::resizeGL(int width, int height) {
    if (!viewer.IsNull()) {
        viewer->SetDefaultBackgroundColor(Quantity_NOC_WHITE);
        viewer->Update();
    }
}

// ================================================================
// Function : dumpGlInfo
// Purpose  :
// ================================================================
void OpenCascadeWidget::dumpGlInfo(bool theIsBasic, bool theToPrint)
{
    TColStd_IndexedDataMapOfStringString aGlCapsDict;
    myView->DiagnosticInformation(aGlCapsDict, theIsBasic ? Graphic3d_DiagnosticInfo_Basic : Graphic3d_DiagnosticInfo_Complete);
    TCollection_AsciiString anInfo;
    for (TColStd_IndexedDataMapOfStringString::Iterator aValueIter(aGlCapsDict); aValueIter.More(); aValueIter.Next())
    {
        if (!aValueIter.Value().IsEmpty())
        {
            if (!anInfo.IsEmpty())
            {
                anInfo += "\n";
            }
            anInfo += aValueIter.Key() + ": " + aValueIter.Value();
        }
    }

    if (theToPrint)
    {
        Message::SendInfo(anInfo);
    }
    myGlInfo = QString::fromUtf8(anInfo.ToCString());
}

void OpenCascadeWidget::paintGL() {
    if (myView->Window().IsNull())
    {
        return;
    }
    Aspect_Drawable aNativeWin = (Aspect_Drawable)winId();
    HDC   aWglDevCtx = wglGetCurrentDC();
    HWND  aWglWin = WindowFromDC(aWglDevCtx);
    aNativeWin = (Aspect_Drawable)aWglWin;
    if (myView->Window()->NativeHandle() != aNativeWin)
    {
        // workaround window recreation done by Qt on monitor (QScreen) disconnection
        Message::SendWarning() << "Native window handle has changed by QOpenGLWidget!";
        initializeGL();
        return;
    }

    Handle(OpenGl_Context) aGlCtx = OcctGlTools::GetGlContext(myView);
    Handle(OpenGl_FrameBuffer) aDefaultFbo = aGlCtx->DefaultFrameBuffer();
    if (aDefaultFbo.IsNull())
    {
        aDefaultFbo = new OcctQtFrameBuffer();
        aGlCtx->SetDefaultFrameBuffer(aDefaultFbo);
    }
    if (!aDefaultFbo->InitWrapper(aGlCtx))
    {
        aDefaultFbo.Nullify();
        Message::DefaultMessenger()->Send("Default FBO wrapper creation failed", Message_Fail);
        QMessageBox::critical(0, "Failure", "Default FBO wrapper creation failed");
        QApplication::exit(1);
        return;
    }

    Graphic3d_Vec2i aViewSizeOld;
    //const QRect aRect = rect(); Graphic3d_Vec2i aViewSizeNew(aRect.right() - aRect.left(), aRect.bottom() - aRect.top());
    Graphic3d_Vec2i aViewSizeNew = aDefaultFbo->GetVPSize();
    Handle(Aspect_NeutralWindow) aWindow = Handle(Aspect_NeutralWindow)::DownCast(myView->Window());
    aWindow->Size(aViewSizeOld.x(), aViewSizeOld.y());
    if (aViewSizeNew != aViewSizeOld)
    {
        aWindow->SetSize(aViewSizeNew.x(), aViewSizeNew.y());
        myView->MustBeResized();
        myView->Invalidate();
        dumpGlInfo(true, false);

        for (const Handle(V3d_View)& aSubviewIter : myView->Subviews())
        {
            aSubviewIter->MustBeResized();
            aSubviewIter->Invalidate();
            aDefaultFbo->SetupViewport(aGlCtx);
        }
    }

    // flush pending input events and redraw the viewer
    Handle(V3d_View) aView = !myFocusView.IsNull() ? myFocusView : myView;
    aView->InvalidateImmediate();
    FlushViewEvents(myContext, aView, true);
}
// =======================================================================
// function : updateView
// purpose  :
// =======================================================================
void OpenCascadeWidget::updateView()
{
    update();
}

void OpenCascadeWidget::DisplayShape(std::vector<TopoDS_Shape>& shapes) {
    for (TopoDS_Shape shape : shapes) {
        Handle(AIS_Shape) aShape = new AIS_Shape(shape);
        myContext->Display(aShape, AIS_Shaded, 0, false);

    }
    viewer->Redraw();
}

// ================================================================
// Function : closeEvent
// Purpose  :
// ================================================================
void OpenCascadeWidget::closeEvent(QCloseEvent* theEvent)
{
    theEvent->accept();
}

// ================================================================
// Function : keyPressEvent
// Purpose  :
// ================================================================
void OpenCascadeWidget::keyPressEvent(QKeyEvent* theEvent)
{
    Aspect_VKey aKey = qtKey2VKey(theEvent->key());
    switch (aKey)
    {
    case Aspect_VKey_Escape:
    {
        QApplication::exit();
        return;
    }
    case Aspect_VKey_F:
    {
        myView->FitAll(0.01, false);
        update();
        return;
    }
    }
    QOpenGLWidget::keyPressEvent(theEvent);
}



void OpenCascadeWidget::mousePressEvent(QMouseEvent* theEvent)
{
    QOpenGLWidget::mousePressEvent(theEvent);
    const Graphic3d_Vec2i aPnt(theEvent->pos().x(), theEvent->pos().y());
    const Aspect_VKeyFlags aFlags = qtMouseModifiers2VKeys(theEvent->modifiers());
    if (!myView.IsNull() && UpdateMouseButtons(aPnt, qtMouseButtons2VKeys(theEvent->buttons()), aFlags, false))
    {       
        updateView();
    }

    if (theEvent->button() == Qt::LeftButton) {
        if (comboBox->currentText().toStdString() != "None")
        {
            myContext->MoveTo(aPnt.x(), aPnt.y(), myView, Standard_True);
            myContext->InitSelected();
            if (myContext->HasSelectedShape()) {
                Handle(SelectMgr_EntityOwner) aSelOwner = myContext->SelectedOwner();
                Handle(StdSelect_BRepOwner)   aBRepOwner = Handle(StdSelect_BRepOwner)::DownCast(aSelOwner);
                
                if (!aBRepOwner.IsNull())
                {
                    TopoDS_Shape aSubShape = aBRepOwner->Shape();
                    //Handle(AIS_Shape) aShape = new AIS_Shape(aSubShape);
                    //Standard_Integer topoDsType = AIS_Shape::SelectionMode(TopAbs_SHAPE);
                    //if (comboBox->currentText().toStdString() == "Face")
                    //{
                    //    topoDsType = AIS_Shape::SelectionMode(TopAbs_FACE);
                    //}
                    //else if (comboBox->currentText().toStdString() == "Edge")
                    //{                        
                    //    topoDsType = AIS_Shape::SelectionMode(TopAbs_EDGE);
                    //}
                    //else if (comboBox->currentText().toStdString() == "Curve")
                    //{
                    //    topoDsType = AIS_Shape::SelectionMode(TopAbs_VERTEX);
                    //}
                    //else if (comboBox->currentText().toStdString() == "Solid")
                    //{
                    //    topoDsType = AIS_Shape::SelectionMode(TopAbs_COMPSOLID);
                    //}
                    //myContext->SetSelectionModeActive(aShape, topoDsType, true, AIS_SelectionModesConcurrency_Multiple, false);
                    //myContext->MoveTo(aPnt.x(), aPnt.y(), myView, Standard_True);
                    //myContext->SelectDetected(AIS_SelectionScheme_Replace);
                    //myContext->UpdateCurrentViewer();
                }
                 //Handle(AIS_InteractiveObject) picked;
                 //picked = myContext->DetectedInteractive();
                 //Handle(AIS_Shape) aShape = Handle(AIS_Shape)::DownCast(picked);
                 //TopoDS_Shape topShape = aShape->Shape();
                 //myContext->SetSelectionModeActive(aShape, AIS_Shape::SelectionMode(TopAbs_FACE), true, AIS_SelectionModesConcurrency_Single, false);
                 //myContext->MoveTo(aNewPos.x(), aNewPos.y(), myView, Standard_True);
                 //myContext->SelectDetected(AIS_SelectionScheme_Replace);
                 //myContext->UpdateCurrentViewer();
            }
        }
       
    }
}

// ////================================================================
// ////Function : mousePressEvent
// ////Purpose  :
// ////================================================================
//void OpenCascadeWidget::mousePressEvent(QMouseEvent* theEvent)
//{
//    QOpenGLWidget::mousePressEvent(theEvent);
//    const Graphic3d_Vec2i aPnt(theEvent->pos().x(), theEvent->pos().y());
//    const Aspect_VKeyFlags aFlags = qtMouseModifiers2VKeys(theEvent->modifiers());
//    if (!myView.IsNull()
//        && UpdateMouseButtons(aPnt,
//            qtMouseButtons2VKeys(theEvent->buttons()),
//            aFlags,
//            false))
//    {
//        updateView();
//    }
//}

// ================================================================
// Function : mouseReleaseEvent
// Purpose  :
// ================================================================
void OpenCascadeWidget::mouseReleaseEvent(QMouseEvent* theEvent)
{
    QOpenGLWidget::mouseReleaseEvent(theEvent);
    const Graphic3d_Vec2i aPnt(theEvent->pos().x(), theEvent->pos().y());
    const Aspect_VKeyFlags aFlags = qtMouseModifiers2VKeys(theEvent->modifiers());
    if (!myView.IsNull()
        && UpdateMouseButtons(aPnt,
            qtMouseButtons2VKeys(theEvent->buttons()),
            aFlags,
            false))
    {
        updateView();
    }
}

// ================================================================
// Function : mouseMoveEvent
// Purpose  :
// ================================================================
void OpenCascadeWidget::mouseMoveEvent(QMouseEvent* theEvent)
{
    QOpenGLWidget::mouseMoveEvent(theEvent);
    const Graphic3d_Vec2i aNewPos(theEvent->pos().x(), theEvent->pos().y());
    if (!myView.IsNull()
        && UpdateMousePosition(aNewPos,
            qtMouseButtons2VKeys(theEvent->buttons()),
            qtMouseModifiers2VKeys(theEvent->modifiers()),
            false))
    {
        myContext->Deactivate();
        if (comboBox->currentText().toStdString() == "Face")
        {
            myContext->Activate(TopAbs_FACE, Standard_True);
        }
        else if (comboBox->currentText().toStdString() == "Edge")
        {
            myContext->Activate(TopAbs_SOLID, Standard_True);
        }
        else if (comboBox->currentText().toStdString() == "Curve")
        {
            myContext->Activate(TopAbs_VERTEX, Standard_True);
        }
        else if (comboBox->currentText().toStdString() == "Sheet")
        {
            myContext->Activate(TopAbs_SHELL, Standard_True);
        }
        else if (comboBox->currentText().toStdString() == "Solid")
        {
            myContext->Activate(TopAbs_EDGE, Standard_True);
        }
        else
        {
            myContext->Activate(TopAbs_COMPOUND, Standard_True);
        }
        updateView();

    }    
}

// ==============================================================================
// function : wheelEvent
// purpose  :
// ==============================================================================
void OpenCascadeWidget::wheelEvent(QWheelEvent* theEvent)
{
    QOpenGLWidget::wheelEvent(theEvent);
#if QT_VERSION >= QT_VERSION_CHECK(5, 14, 0)
    const Graphic3d_Vec2i aPos(Graphic3d_Vec2d(theEvent->position().x(), theEvent->position().y()));
#else
    const Graphic3d_Vec2i aPos(theEvent->pos().x(), theEvent->pos().y());
#endif
    if (myView.IsNull())
    {
        return;
    }

    if (!myView->Subviews().IsEmpty())
    {
        Handle(V3d_View) aPickedView = myView->PickSubview(aPos);
        if (!aPickedView.IsNull()
            && aPickedView != myFocusView)
        {
            // switch input focus to another subview
            OnSubviewChanged(myContext, myFocusView, aPickedView);
            updateView();
            return;
        }
    }

    if (UpdateZoom(Aspect_ScrollDelta(aPos, double(theEvent->angleDelta().y()) / 8.0)))
    {
        updateView();
    }
}

std::vector<TopoDS_Shape> OpenCascadeWidget::CreateLine() {
    gp_Pnt p1(0, 0, 0);
    gp_Pnt p2(10, 0, 0);
    Handle(Geom_Line) geomLine = new Geom_Line(p1, gp_Dir(1, 0, 0));
    TopoDS_Edge edge = BRepBuilderAPI_MakeEdge(geomLine, p1, p2);
    gp_Pnt origin(0.0, 0.0, 0.0);
    gp_Dir direction(0.0, 0.0, 1.0);
    gp_Pnt p3(0, 0, 10);
    gp_Lin line(origin, direction);
    TopoDS_Edge edge1 = BRepBuilderAPI_MakeEdge(line, p1, p3);

    gp_Vec vec(p2, p3);        // Vector from p1 to p2
    gp_Dir dir(vec);           // Convert vector to direction

    gp_Lin line1(p2, dir);
    TopoDS_Edge edge2 = BRepBuilderAPI_MakeEdge(line1, p2, p3);
    std::vector<TopoDS_Shape> shapes;
    shapes.push_back(edge);
    shapes.push_back(edge1);
    shapes.push_back(edge2);
    return shapes;
}

std::vector<TopoDS_Shape> OpenCascadeWidget::OpenBrepFile(const std::string& filePath) {
    BRep_Builder builder;
    std::ifstream file(filePath);
    if (!file) {
        std::cerr << "Error : cannot open BRep file : " << filePath << std::endl;
    }
    TopoDS_Shape shape;
    BRepTools::Read(shape, file, builder);
    std::vector<TopoDS_Shape> shapes;
    shapes.push_back(shape);
    DisplayShape(shapes);
    return shapes;
}

bool OpenCascadeWidget::ExportSTEPFile(const std::vector<TopoDS_Shape>& shapes, const std::string& filename) {
    STEPControl_Writer writer;
    for (const auto& shape : shapes) {
        writer.Transfer(shape, STEPControl_AsIs);
    }

    if (writer.Write(filename.c_str()) != IFSelect_RetDone) {
        std::cerr << "Failed to write STEP file: " << filename << std::endl;
        return false;
    }

    std::cout << "Successfully wrote STEP file: " << filename << std::endl;
    return true;
}

