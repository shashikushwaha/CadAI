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
#include "VTKWidget.h"
#include "block.h"
#include <memory>
#include <QStandardItemModel>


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
     vtkSmartPointer<vtkRenderWindow> mRenderWindow;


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

    std::shared_ptr<VTKWidget> vtkWidget;
    vtkSmartPointer<vtkRenderer> mRenderer;
    vtkSmartPointer<vtkRenderWindowInteractor> mInteractor;
    std::map<vtkActor*, TopoDS_Shape> actorShapeMap;
    vtkSmartPointer<vtkCellPicker> picker;
    void OnLeftMouseClick();
};
#endif // CADAI_H
