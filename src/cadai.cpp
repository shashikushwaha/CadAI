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
#include "DialogPoint.h"
#include <QSplitter>
#include <QStandardItemModel>
#include <QStandardItem>
#include <QTreeWidget>
#include <QTreeWidgetItem>
#include <QMouseEvent>
#include "OpenCascadeWidget.h"
#include <WNT_Window.hxx>
#include <OpenGl_GraphicDriver.hxx>
#include <Xw_Window.hxx>
#include <BRepTools.hxx>
#include <TopExp_Explorer.hxx>
#include <TopoDS.hxx>
#include <Geom_Plane.hxx>
#include <BRepBuilderAPI_MakeFace.hxx>



CadAI::CadAI(QWidget *parent)
    : QMainWindow(parent)
    , ui(new Ui::CadAI)
{

    ui->setupUi(this);
    QSplitter *splitter = new QSplitter(Qt::Horizontal, this);
    this->openCascadeWidget = new OpenCascadeWidget(this, ui->comboBoxFilterTopoDs);
    //update();
    //qApp->processEvents();
    splitter->addWidget(ui->frame);
    splitter->addWidget(this->openCascadeWidget);
    splitter->setSizes({ 100, 400 });
    QHBoxLayout *OpenGlLayout = new QHBoxLayout();
    OpenGlLayout->addWidget(splitter);

    OpenGlLayout->setContentsMargins(0, 20, 10, 0);
    ui->centralwidget->setLayout(OpenGlLayout);

    ui->frame->setSizePolicy(QSizePolicy::Expanding, QSizePolicy::Expanding);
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

    featureTableLayout->addWidget(treeWidgetNavigator);
    featureTableLayout->setContentsMargins(0,0,0,0);
    ui->frame->setLayout(featureTableLayout);

    setCentralWidget(ui->centralwidget);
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

}

CadAI::~CadAI()
{
    delete ui;
}

void CadAI::on_actionUnite_triggered()
{
    //this->vtkWidget->DrawSphere();
}


void CadAI::on_actionSubtract_triggered()
{

}


void CadAI::on_actionIntersection_triggered()
{

}

// ================================================================
// Function : mouseMoveEvent
// Purpose  :
// ================================================================
//void CadAI::mousePressEvent(QMouseEvent* theEvent)
//{
//    this->openCascadeWidget->mousePressEvent(theEvent, this->ui->comboBoxFilterTopoDs->currentText().toStdString());
//}



void CadAI::on_actionImport_triggered()
{
    //QString fileName = QFileDialog::getOpenFileName(this, "select step file", QDir::homePath(), "STEP Files(*.step *.stp)");
    //setWindowTitle(fileName);
    //this->openCascadeWidget->ImportSTEPFile(fileName.toStdString());
    //ui->statusbar->showMessage("STEP file imported successfully." + fileName);

}


void CadAI::on_actionSave_As_triggered()
{

}


void CadAI::on_actionOpen_triggered()
{
    QString fileName = QFileDialog::getOpenFileName(this, "select Brep file", QDir::homePath(), "BRep Files(*.brep)");
    setWindowTitle(fileName);
    this->openCascadeWidget->OpenBrepFile(fileName.toStdString());
    ui->statusbar->showMessage("The file opened successfully. " + fileName);
}


void CadAI::on_actionNew_triggered()
{
    //this->mRenderer->RemoveAllViewProps();
    //this->mRenderer->ResetCamera();
    //this->mRenderWindow->Render();
    //this->ui->openGLWidget->update();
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
    //QString fileName = QFileDialog::getSaveFileName(this, "Save as");
    //setWindowTitle(fileName);
    //std::vector<TopoDS_Shape> allShapesOnWindow = this->openCascadeWidget->GetDisplayedShapes();
    //this->vtkWidget->ExportSTEPFile(allShapesOnWindow, fileName.toStdString());
    //ui->statusbar->showMessage("The file saved successfully. " + fileName);
}


void CadAI::on_actionBlock_triggered()
{
    std::unique_ptr<Block> block = std::make_unique<Block>(this);
    if(block->exec() == QDialog::Accepted){
        std::vector<double> origin = block->GetOrigin();
        std::vector<double> blockDimensions = block->GetBlockDimensions();
        gp_Pnt p1(origin[0], origin[1], origin[2]);
        TopoDS_Shape s1 = BRepPrimAPI_MakeBox(p1, blockDimensions[0], blockDimensions[1], blockDimensions[2]);
        std::vector< TopoDS_Shape> shapes;
        shapes.push_back(s1);

        //for (TopExp_Explorer exp(s1, TopAbs_FACE); exp.More(); exp.Next()) {
        //    TopoDS_Face aCurrentFace = TopoDS::Face(exp.Current());

        //    //Recover the geometric plane	
        //    TopLoc_Location location;
        //    Handle(Geom_Surface) aGeometricSurface = BRep_Tool::Surface(aCurrentFace, location);

        //    Handle(Geom_Plane) aPlane = Handle(Geom_Plane)::DownCast(aGeometricSurface);
        //    TopoDS_Face face = BRepBuilderAPI_MakeFace(aPlane->Pln(), -100, 100, -100, 100);
        //    TopoDS_Shape shape = face;
        //    shapes.push_back(shape);

        //}
        this->openCascadeWidget->DisplayShape(shapes);
        ui->statusbar->showMessage("Block Created.");
    }   
}


void CadAI::on_actionFit_2_triggered()
{
 /*   this->vtkWidget->FitView();
    ui->statusbar->showMessage("Fit View.");*/
}

void CadAI::on_CreateLine_triggered()
{
    auto shapes = this->openCascadeWidget->CreateLine();
    this->openCascadeWidget->DisplayShape(shapes);
}


void CadAI::on_CreatePoint_triggered()
{
    std::unique_ptr<DialogPoint> dialogPoint = std::make_unique<DialogPoint>(this);
    if(dialogPoint->exec() == QDialog::Accepted) {
        std::vector<double> origin = dialogPoint->GetOrigin();
        std::unique_ptr<Point> pointObj = std::make_unique<Point>();
        auto shapes =pointObj->CreatePoint(origin[0], origin[1], origin[2]);
        this->openCascadeWidget->DisplayShape(shapes);
    }

}


void CadAI::on_tableView_activated(const QModelIndex &index)
{

}

//void CadAI::OnLeftMouseClick()
//{
    //// Get the mouse click position from the interactor
    //int* clickPos = mInteractor->GetEventPosition();

    //// Perform the picking at the mouse click position
    //picker->Pick(clickPos[0], clickPos[1], 0, mRenderer);

    //double pickedPoint[3];
    //picker->GetPickPosition(pickedPoint);
    //// Check if an actor was picked
    //vtkActor* pickedActor = vtkActor::SafeDownCast(picker->GetActor());
    //if (pickedActor)
    //{
    //    if(ui->comboBoxFilterTopoDs->currentText() != "None"){
    //        pickedActor->GetProperty()->SetColor(1, 0, 0);
    //       auto allSelectedShape =  this->vtkWidget->findClosestTopoDS(pickedPoint, ui->comboBoxFilterTopoDs->currentText().toStdString());
    //       auto allActor = this->vtkWidget->AddShapeToRender(allSelectedShape);           
    //       for each (auto oneActor in allActor)
    //       {
    //           oneActor->GetProperty()->SetColor(1, 1,1);
    //           break;
    //       }
    //    }

    //}
    //else
    //{
    //    std::cout << "No actor picked!" << std::endl;
    //}
//}


