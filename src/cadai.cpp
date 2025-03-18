#include "cadai.h"
#include <ui_cadai.h>
#include <vector>
#include <QFileDialog>

CadAI::CadAI(QWidget *parent)
    : QMainWindow(parent)
    , ui(new Ui::CadAI)
{
    ui->setupUi(this);
    vtkWidget = new VTKWidget(this);
    setCentralWidget(vtkWidget);
}

CadAI::~CadAI()
{
    delete ui;
    delete vtkWidget;
    delete block;
}

void CadAI::on_actionUnite_triggered()
{
    this->vtkWidget->DrawSphere();
}


void CadAI::on_actionSubtract_triggered()
{

}


void CadAI::on_actionIntersection_triggered()
{

}


void CadAI::on_actionImport_triggered()
{
    QString fileName = QFileDialog::getOpenFileName(this, "select step file");
    std::vector<TopoDS_Shape> allShapesOnWindow = this->vtkWidget->GetDisplayedShapes();
    this->vtkWidget->OpenSTEPtoShapes(fileName.toStdString());
    setWindowTitle(fileName);
}


void CadAI::on_actionSave_As_triggered()
{

}


void CadAI::on_actionClose_triggered()
{

}


void CadAI::on_actionOpen_triggered()
{

}


void CadAI::on_actionNew_triggered()
{

}


void CadAI::on_actionExit_triggered()
{

}


void CadAI::on_actionClose_2_triggered()
{

}

void CadAI::on_actionCube_triggered()
{
    this->block = new Block();
    this->block->show();
    if(this->block->exec() == QDialog::Accepted){
        std::vector<double> origin = this->block->GetOrigin();
        std::vector<double> blockDimensions = this->block->GetBlockDimensions();
        this->vtkWidget->CreateBlock(origin, blockDimensions);
    }

}


void CadAI::on_actionExport_triggered()
{
    QString fileName = QFileDialog::getSaveFileName(this, "Save as");
    std::vector<TopoDS_Shape> allShapesOnWindow = this->vtkWidget->GetDisplayedShapes();
    this->vtkWidget->WriteShapesToSTEP(allShapesOnWindow, fileName.toStdString());
    setWindowTitle(fileName);

}

