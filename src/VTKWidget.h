#ifndef VTKWIDGET_H
#define VTKWIDGET_H

#include <QMainWindow>
#include <QWidget>
#include <QMouseEvent>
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
#include <vtkSmartPointer.h>
#include <vtkCylinderSource.h>
#include <vtkExtractEdges.h>

#include <TopoDS_Shape.hxx>

class VTKWidget
{

public:
    explicit VTKWidget(vtkSmartPointer<vtkRenderWindow>& mRenderWindow, vtkSmartPointer<vtkRenderer>& mRenderer);
    ~VTKWidget();
    //vtkSmartPointer<vtkActor> CreateCube();
    vtkSmartPointer<vtkActor> CreateUnitFeature();
    void ExportToSTEP(const TopoDS_Shape& shape, const std::string& filename);
    void GetPoints(vtkSmartPointer<vtkCylinderSource>& cylinderSourve, vtkSmartPointer<vtkExtractEdges>& extractEdges);
    void DrawSphere();
    void CreateLine();
    void CreateBlock(std::vector<double>& origin, std::vector<double>& dimension );    
    std::vector<TopoDS_Shape> GetDisplayedShapes() const;
    bool ExportSTEPFile(const std::vector<TopoDS_Shape>& shapes, const std::string& filename);
    std::vector<TopoDS_Shape> ImportSTEPFile(const std::string& filename);
    void OpenBrepFile(const std::string& filePath);
    void FitView();
    void AddShapeToRender(std::vector<TopoDS_Shape>& shapes, float pointSize = 0.0);
protected:
    // void mousePressEvent(QMouseEvent *event) override;



private:
    vtkSmartPointer<vtkRenderer> mRenderer;
    vtkSmartPointer<vtkRenderWindow> mRenderWindow;
    vtkSmartPointer<vtkRenderWindowInteractor> mInteractor;
    std::map<vtkActor*, TopoDS_Shape> actorShapeMap;
    vtkSmartPointer<vtkCellPicker> picker;

};

#endif // VTKWIDGET_H
