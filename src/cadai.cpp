#include "cadai.h"
#include <ui_cadai.h>
#include <vector>
#include <QFileDialog>
#include <QHBoxLayout>
#include <QVBoxLayout>
#include <QTableView>
#include <QFrame>
#include <memory>
#include <point.h>
#include <VTKWidget.h>
#include "DialogPoint.h"
#include <QSplitter>
#include <QStandardItemModel>
#include <QStandardItem>
#include <QTreeWidget>
#include <QTreeWidgetItem>
#include <QMouseEvent>
#include <vtkCellPicker.h>
#include <vtkProperty.h>


CadAI::CadAI(QWidget *parent)
    : QMainWindow(parent)
    , ui(new Ui::CadAI)
    , mRenderer(vtkSmartPointer<vtkRenderer>::New())
    , picker(vtkSmartPointer<vtkCellPicker>::New())
{
    ui->setupUi(this);

    QSplitter *splitter = new QSplitter(Qt::Horizontal, this);
    splitter->addWidget(ui->frame);
    splitter->addWidget(ui->openGLWidget);
    splitter->setSizes({100, 400});

    QHBoxLayout *OpenGlLayout = new QHBoxLayout();
    OpenGlLayout->addWidget(splitter);

    OpenGlLayout->setContentsMargins(0, 20, 10, 0);
    ui->centralwidget->setLayout(OpenGlLayout);

    ui->frame->setSizePolicy(QSizePolicy::Expanding, QSizePolicy::Expanding);
    ui->openGLWidget->setSizePolicy(QSizePolicy::Expanding, QSizePolicy::Expanding);
    ui->openGLWidget->setMinimumSize(0, 0);
    ui->frame->setMinimumSize(0, 0);

    QVBoxLayout *featureTableLayout = new QVBoxLayout();
    featureTableLayout->setStretch(0,1);

    QTreeWidget *treeWidgetNavigator = new QTreeWidget(this);
    treeWidgetNavigator->setHeaderLabels({"Name", "Type"});

    QTreeWidgetItem *parentItem = new QTreeWidgetItem(treeWidgetNavigator);
    parentItem->setText(0, "Model History");
    parentItem->setText(1, "Layer");

    QTreeWidgetItem *childItem = new QTreeWidgetItem(parentItem);
    childItem->setText(0, "Datum Coordinate system");
    childItem->setText(1, "1");
    childItem->setFlags(childItem->flags() | Qt::ItemIsEditable);

    QTreeWidgetItem *childItem1 = new QTreeWidgetItem(parentItem);
    childItem1->setText(0, "Block(1)");
    childItem1->setText(1, "1");
    childItem1->setFlags(childItem->flags() | Qt::ItemIsEditable);

    treeWidgetNavigator->addTopLevelItem(parentItem);
    // navigationTree->

    featureTableLayout->addWidget(treeWidgetNavigator);
    featureTableLayout->setContentsMargins(0,0,0,0);
    ui->frame->setLayout(featureTableLayout);

    mRenderWindow = ui->openGLWidget->renderWindow();
    mRenderWindow->AddRenderer(mRenderer);
    mInteractor = mRenderWindow->GetInteractor();
    mInteractor->Initialize();
    picker->SetTolerance(0.001);
    mRenderer->SetBackground(0.26, 0.51, 1.02);
    mRenderer->ResetCamera();
    mRenderWindow->Render();

    ui->toolBarHome->hide();
    ui->toolBarFile->show();
    ui->toolBarCurve->hide();
    ui->toolBarView->hide();
    connect(ui->menubar, &QMenuBar::hovered, this, [this](QAction *action) {
        if (action) {
            if (action->menu() == ui->menuFile) {
                ui->toolBarHome->hide();
                ui->toolBarFile->show();
                ui->toolBarCurve->hide();
                ui->toolBarView->hide();
            } else if (action->menu() == ui->menuHome) {
                ui->toolBarHome->show();
                ui->toolBarFile->hide();
                ui->toolBarCurve->hide();
                ui->toolBarView->hide();
            } else if (action->menu() == ui->menuCurve) {
                ui->toolBarHome->hide();
                ui->toolBarFile->hide();
                ui->toolBarCurve->show();
                ui->toolBarView->hide();
            } else if(action->menu() == ui->menuView){
                ui->toolBarHome->hide();
                ui->toolBarFile->hide();
                ui->toolBarCurve->hide();
                ui->toolBarView->show();
            }
        } else {
            ui->toolBarHome->hide();
            ui->toolBarFile->hide();
            ui->toolBarCurve->hide();
            ui->toolBarView->hide();
        }
    });

    // Connect the left mouse button press event to the handler
    mInteractor->AddObserver(vtkCommand::LeftButtonPressEvent, this, &CadAI::OnLeftMouseClick);
   this->vtkWidget = std::make_shared<VTKWidget>(this->mRenderWindow, this->mRenderer);
}

CadAI::~CadAI()
{
    delete ui;
}

// void CadAI::mousePressEvent(QMouseEvent *event)
// {
//     if (event->button() == Qt::RightButton) // Right-click event
//     {
//         int x = event->pos().x();
//         int y = this->height() - event->pos().y(); // Convert Qt coords to VTK

//         this->picker->Pick(x, y, 0, mRenderer);

//         vtkActor *pickedActor = picker->GetActor();
//         if (pickedActor)
//         {
//             pickedActor->GetProperty()->SetColor(1, 0, 0);
//             mRenderWindow()->Render();
//         }
//     }
//     // QVTKOpenGLNativeWidget *vtk = new QVTKOpenGLNativeWidget(this);
//     // vtk->mousePressEvent(event);
// }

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
    this->vtkWidget->ImportSTEPFile(fileName.toStdString());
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
    this->mRenderer->RemoveAllViewProps();
    this->mRenderer->ResetCamera();
    this->mRenderWindow->Render();
    this->ui->openGLWidget->update();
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
    this->vtkWidget->ExportSTEPFile(allShapesOnWindow, fileName.toStdString());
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


void CadAI::on_CreatePoint_triggered()
{
    std::unique_ptr<DialogPoint> dialogPoint = std::make_unique<DialogPoint>(this);
    if(dialogPoint->exec() == QDialog::Accepted) {
        std::vector<double> origin = dialogPoint->GetOrigin();
        std::unique_ptr<Point> pointObj = std::make_unique<Point>(this->vtkWidget);
        pointObj->CreatePoint(origin[0], origin[1], origin[2]);
    }

}


void CadAI::on_tableView_activated(const QModelIndex &index)
{

}

void CadAI::OnLeftMouseClick()
{
    // Get the mouse click position from the interactor
    int* clickPos = mInteractor->GetEventPosition();

    // Perform the picking at the mouse click position
    picker->Pick(clickPos[0], clickPos[1], 0, mRenderer);

    // Check if an actor was picked
    vtkActor* pickedActor = vtkActor::SafeDownCast(picker->GetActor());
    if (pickedActor)
    {
        if(ui->comboBoxFilterTopoDs->currentText() == "Solid"){
            pickedActor->GetProperty()->SetColor(1, 0, 0);
        }

    }
    else
    {
        std::cout << "No actor picked!" << std::endl;
    }
}


