#ifndef CADAI_H
#define CADAI_H

#include <QMainWindow>
#include <QWidget>
#include <QVTKOpenGLNativeWidget.h>
#include <QMouseEvent>
#include <vtkRenderWindow.h>
#include <vtkRenderWindowInteractor.h>
#include <vtkCellPicker.h>
#include <vtkActor.h>
#include <vtkRenderer.h>
#include <vtkGenericRenderWindowInteractor.h>
#include <QVTKInteractor.h>
#include "block.h"
#include <memory>
#include <QStandardItemModel>

#include <Aspect_Handle.hxx>
#include <AIS_InteractiveContext.hxx>
#include <V3d_Viewer.hxx>
#include <V3d_View.hxx>
#include <OpenGl_GraphicDriver.hxx>
#include <Graphic3d_GraphicDriver.hxx>
#include <BRepPrimAPI_MakeBox.hxx>
#include <AIS_Shape.hxx>
#include "OpenCascadeWidget.h"


QT_BEGIN_NAMESPACE
namespace Ui {
class CadAI;
}
QT_END_NAMESPACE

class CadAI : public QMainWindow
{
    Q_OBJECT

public:
    CadAI(QWidget *parent = nullptr);
    ~CadAI();
     Ui::CadAI *ui;



 protected:
        // void mousePressEvent(QMouseEvent *event);

 private slots:
    void on_actionUnite_triggered();

    void on_actionSubtract_triggered();

    void on_actionIntersection_triggered();

    void on_actionImport_triggered();

    void on_actionSave_As_triggered();

    void on_actionOpen_triggered();

    void on_actionNew_triggered();

    void on_actionExit_triggered();

    void on_actionClose_2_triggered();

    void on_actionExport_triggered();

    void on_actionBlock_triggered();

    void on_actionFit_2_triggered();
    void on_CreateLine_triggered();


    void on_CreatePoint_triggered();

    void on_tableView_activated(const QModelIndex &index);

private:
    OpenCascadeWidget* openCascadeWidget;


};
#endif // CADAI_H
