#ifndef CADAI_H
#define CADAI_H

#include <QMainWindow>
#include "VTKWidget.h"
#include "block.h"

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

private slots:
    void on_actionUnite_triggered();

    void on_actionSubtract_triggered();

    void on_actionIntersection_triggered();

    void on_actionImport_triggered();

    void on_actionSave_As_triggered();

    void on_actionClose_triggered();

    void on_actionOpen_triggered();

    void on_actionNew_triggered();

    void on_actionExit_triggered();

    void on_actionClose_2_triggered();

    void on_actionExport_triggered();

    void on_actionBlock_triggered();

    void on_actionFit_2_triggered();

private:
    Ui::CadAI *ui;
    VTKWidget* vtkWidget;
    Block* block;
};
#endif // CADAI_H
