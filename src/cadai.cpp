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
    // OpenGlLayout->addWidget(ui->frame);
    // OpenGlLayout->addWidget(ui->openGLWidget);
    // OpenGlLayout->setStretchFactor(ui->frame, 1);
    // OpenGlLayout->setStretchFactor(ui->openGLWidget, 4);
    OpenGlLayout->setContentsMargins(0, 20, 10, 0);
    ui->centralwidget->setLayout(OpenGlLayout);

    ui->frame->setSizePolicy(QSizePolicy::Expanding, QSizePolicy::Expanding);
    ui->openGLWidget->setSizePolicy(QSizePolicy::Expanding, QSizePolicy::Expanding);
    ui->openGLWidget->setMinimumSize(0, 0);
    ui->frame->setMinimumSize(0, 0);

    QVBoxLayout *featureTableLayout = new QVBoxLayout();
    featureTableLayout->setStretch(0,1);

    QTableView *featureTable = new QTableView();
    featureTable->setSizePolicy(QSizePolicy::Expanding, QSizePolicy::Expanding);
    // FeatureTableModel *model = new FeatureTableModel(this);
    featureTable->setModel(this->SetFeatureTableModel());
    featureTableLayout->addWidget(featureTable);
    featureTableLayout->setContentsMargins(0,0,0,0);
    ui->frame->setLayout(featureTableLayout);

    // setCentralWidget(splitter);

    // QVBoxLayout *filterLayout = new QVBoxLayout();
    // ui->frameMainFilter->setMinimumSize(0, 0);
    // ui->frameMainFilter->setSizePolicy(QSizePolicy::Expanding, QSizePolicy::MinimumExpanding);
    // filterLayout->addWidget(ui->frameMainFilter);
    // filterLayout->setStretch(0, 1);
    // filterLayout->setContentsMargins(0, 0, 0, 0);
    // ui->centralwidget->setLayout(filterLayout);


    mRenderWindow = ui->openGLWidget->renderWindow();
    mRenderWindow->AddRenderer(mRenderer);
    mInteractor = mRenderWindow->GetInteractor();
    mInteractor->Initialize();
    picker->SetTolerance(0.001);
    mRenderer->SetBackground(0.26, 0.51, 1.02);
    // mRenderer->GetActiveCamera()->Zoom(1.5);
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

   this->vtkWidget = std::make_shared<VTKWidget>(this->mRenderWindow, this->mRenderer);
}

CadAI::~CadAI()
{
    delete ui;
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

QStandardItemModel* CadAI::SetFeatureTableModel()
{
    QStandardItemModel *model = new QStandardItemModel(3, 2, this);
    model->setHorizontalHeaderLabels({"Feature", "Layer"});

    // Populate the model with data and set row colors
    for (int row = 0; row < 3; ++row) {
        for (int col = 0; col < 2; ++col) {
            QStandardItem *item = new QStandardItem(QString("Feature %1 %2").arg(row+1).arg(col+1));
            model->setItem(row, col, item);

            // Color the entire row differently (e.g., set alternate row colors)
            if (row % 2 == 0) {
                // Even rows: Set light blue color for entire row
                item->setBackground(QBrush(Qt::lightGray));  // Set background color for the item
            } else {
                // Odd rows: Set light green color for entire row
                item->setBackground(QBrush(Qt::green));  // Set background color for the item
            }
        }
    }

    return model;
}

