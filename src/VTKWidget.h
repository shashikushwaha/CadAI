#ifndef VTKWIDGET_H
#define VTKWIDGET_H

#include <QVTKOpenGLNativeWidget.h>
#include <QMouseEvent>
#include <vtkSmartPointer.h>
#include <vtkRenderer.h>
#include <vtkRenderWindow.h>
#include <vtkRenderWindowInteractor.h>
#include <vtkCellPicker.h>
#include <vtkActor.h>

#include "VTKWidget.h"
#include <QMainWindow>
#include <QWidget>
#include <QMouseEvent>
#include <vtkCellPicker.h>
#include <QVTKOpenGLNativeWidget.h>
#include <vtkRenderer.h>
#include <vtkRenderWindow.h>
#include <vtkGenericRenderWindowInteractor.h>
#include <vtkSmartPointer.h>
#include <vtkCylinderSource.h>
#include <vtkExtractEdges.h>
#include <QVTKInteractor.h>
#include <TopoDS_Shape.hxx>

class VTKWidget : public QVTKOpenGLNativeWidget
{
    Q_OBJECT

public:
    explicit VTKWidget(QWidget *parent = nullptr);
    vtkSmartPointer<vtkActor> CreateCube();
    vtkSmartPointer<vtkActor> CreateUnitFeature();
    void ExportToSTEP(const TopoDS_Shape& shape, const std::string& filename);
    void GetPoints(vtkSmartPointer<vtkCylinderSource>& cylinderSourve, vtkSmartPointer<vtkExtractEdges>& extractEdges);
    void DrawSphere();
    void CreateBlock(std::vector<double>& origin, std::vector<double>& dimension );
    vtkSmartPointer<vtkRenderWindow> mRenderWindow;

protected:
    void mousePressEvent(QMouseEvent *event) override; // Override properly

private:
    vtkSmartPointer<vtkRenderer> mRenderer;
    vtkSmartPointer<vtkRenderWindowInteractor> mInteractor;
    
    vtkSmartPointer<vtkCellPicker> picker;

};

#endif // VTKWIDGET_H
