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
    //vtkSmartPointer<vtkActor> CreateCube();
    vtkSmartPointer<vtkActor> CreateUnitFeature();
    void ExportToSTEP(const TopoDS_Shape& shape, const std::string& filename);
    void GetPoints(vtkSmartPointer<vtkCylinderSource>& cylinderSourve, vtkSmartPointer<vtkExtractEdges>& extractEdges);
    void DrawSphere();
    void CreateLine();
    void CreateBlock(std::vector<double>& origin, std::vector<double>& dimension );
    vtkSmartPointer<vtkRenderWindow> mRenderWindow;
    std::vector<TopoDS_Shape> GetDisplayedShapes() const;
    bool WriteShapesToSTEP(const std::vector<TopoDS_Shape>& shapes, const std::string& filename);
    std::vector<TopoDS_Shape> OpenSTEPtoShapes(const std::string& filename);
    void OpenBrepFile(const std::string& filePath);
    void FitView();
protected:
    void mousePressEvent(QMouseEvent *event) override;
    void AddShapeToRender(std::vector<TopoDS_Shape>& shapes);


private:
    vtkSmartPointer<vtkRenderer> mRenderer;
    vtkSmartPointer<vtkRenderWindowInteractor> mInteractor;
    std::map<vtkActor*, TopoDS_Shape> actorShapeMap;
    vtkSmartPointer<vtkCellPicker> picker;

};

#endif // VTKWIDGET_H
