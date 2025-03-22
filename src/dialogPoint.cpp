#include "dialogPoint.h"
#include "ui_dialogPoint.h"
#include <vector>
#include <QDoubleValidator>
#include <QLineEdit>

DialogPoint::DialogPoint(QWidget *parent)
    : QDialog(parent)
    , ui(new Ui::DialogPoint)
{
    ui->setupUi(this);
    QDoubleValidator* validator = new QDoubleValidator(0.0, 1000.0, 6, this);
    ui->lineEditXCor->setValidator(validator);
    ui->lineEditXCor->setText("0.00");
    ui->lineEditYCor->setValidator(validator);
    ui->lineEditYCor->setText("0.00");
    ui->lineEditZCor->setValidator(validator);
    ui->lineEditZCor->setText("0.00");
}

DialogPoint::~DialogPoint()
{
    delete ui;
}

std::vector<double> DialogPoint::GetOrigin() const {
    std::vector<double> origin;
    origin.push_back(ui->lineEditXCor->text().toDouble());
    origin.push_back(ui->lineEditYCor->text().toDouble());
    origin.push_back(ui->lineEditZCor->text().toDouble());
    return origin;
}

void DialogPoint::on_buttonBox_accepted()
{

}

