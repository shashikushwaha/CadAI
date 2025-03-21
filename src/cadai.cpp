#include "cadai.h"
#include <ui_cadai.h>
#include <vector>
#include <QFileDialog>

CadAI::CadAI(QWidget *parent)
    : QMainWindow(parent)
    , ui(new Ui::CadAI)
{
    ui->setupUi(this);

    ui->toolBarHome->hide();
    ui->toolBarFile->hide();
    ui->toolBarCurve->hide();
    connect(ui->menubar, &QMenuBar::hovered, this, [this](QAction *action) {
        if (action) {
            if (action->menu() == ui->menuFile) {
                ui->toolBarHome->hide();
                ui->toolBarFile->show();
                ui->toolBarCurve->hide();
            } else if (action->menu() == ui->menuHome) {
                ui->toolBarHome->show();
                ui->toolBarFile->hide();
                ui->toolBarCurve->hide();
            } else if (action->menu() == ui->menuCurve) {
                ui->toolBarHome->hide();
                ui->toolBarFile->hide();
                ui->toolBarCurve->show();
            }
        } else {
            ui->toolBarHome->hide();
            ui->toolBarFile->hide();
            ui->toolBarCurve->hide();
        }
    });


    // connect(ui->menuHome, &QMenu::aboutToShow, this, [this]() {
    //     ui->toolBarHome->show();
    //     ui->toolBarFile->hide();
    //     ui->toolBarCurve->hide();
    // });
    // connect(ui->menuFile, &QMenu::aboutToShow, this, [this]() {
    //     ui->toolBarFile->show();
    //      ui->toolBarHome->hide();
    //      ui->toolBarCurve->hide();
    // });
    // connect(ui->menuCurve, &QMenu::aboutToShow, this, [this]() {
    //     ui->toolBarCurve->show();
    //     ui->toolBarHome->hide();
    //     ui->toolBarFile->hide();
    // });

    // ui->menuHome->addAction(ui->toolBarHome->toggleViewAction());
    vtkWidget = new VTKWidget(ui->centralwidget);

    setCentralWidget(vtkWidget);
}

CadAI::~CadAI()

{
    delete ui;
    delete vtkWidget;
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
    QString fileName = QFileDialog::getOpenFileName(this, "select step file", QDir::homePath(), "STEP Files(*.step *.stp)");
    setWindowTitle(fileName);
    this->vtkWidget->OpenSTEPtoShapes(fileName.toStdString());
    ui->statusbar->showMessage("STEP file imported successfully." + fileName);

}


void CadAI::on_actionSave_As_triggered()
{

}


void CadAI::on_actionOpen_triggered()
{
    QString fileName = QFileDialog::getOpenFileName(this, "select Brep file", QDir::homePath(), "BRep Files(*.brep)");
    setWindowTitle(fileName);
    this->vtkWidget->OpenBrepFile(fileName.toStdString());
    ui->statusbar->showMessage("The file opened successfully. " + fileName);
}


void CadAI::on_actionNew_triggered()
{

}


void CadAI::on_actionExit_triggered()
{    
    QApplication::quit();
}


void CadAI::on_actionClose_2_triggered()
{
    this->close();
}

void CadAI::on_actionExport_triggered()
{
    QString fileName = QFileDialog::getSaveFileName(this, "Save as");
    setWindowTitle(fileName);
    std::vector<TopoDS_Shape> allShapesOnWindow = this->vtkWidget->GetDisplayedShapes();
    this->vtkWidget->WriteShapesToSTEP(allShapesOnWindow, fileName.toStdString());    
    ui->statusbar->showMessage("The file saved successfully. " + fileName);
}


void CadAI::on_actionBlock_triggered()
{
    std::unique_ptr<Block> block = std::make_unique<Block>(this);
    if(block->exec() == QDialog::Accepted){
        std::vector<double> origin = block->GetOrigin();
        std::vector<double> blockDimensions = block->GetBlockDimensions();
        this->vtkWidget->CreateBlock(origin, blockDimensions);
        ui->statusbar->showMessage("Block Created.");
    }   
}


void CadAI::on_actionFit_2_triggered()
{
    this->vtkWidget->FitView();
    ui->statusbar->showMessage("Fit View.");
}

void CadAI::on_CreateLine_triggered()
{
    this->vtkWidget->CreateLine();
}

