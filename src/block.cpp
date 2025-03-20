#include "block.h"
#include "ui_block.h"
#include <vector>
#include <QDoubleValidator>
#include <QLineEdit>

Block::Block(QWidget *parent)
    : QDialog(parent)
    , ui(new Ui::Block)
{
    ui->setupUi(this);
    QDoubleValidator* validator = new QDoubleValidator(0.0, 1000.0, 6, this);
    ui->lineEditXCor->setValidator(validator);
    ui->lineEditXCor->setText("0.00");
    ui->lineEditYCor->setValidator(validator);
    ui->lineEditYCor->setText("0.00");
    ui->lineEditZCor->setValidator(validator);
    ui->lineEditZCor->setText("0.00");
    ui->lineEditXLength->setValidator(validator);
    ui->lineEditYLength->setValidator(validator);
    ui->lineEditZLength->setValidator(validator);
    
}

Block::~Block()
{
    delete ui;
}

std::vector<double> Block::GetOrigin() const {
    std::vector<double> origin;
    origin.push_back(ui->lineEditXCor->text().toDouble());
    origin.push_back(ui->lineEditYCor->text().toDouble());
    origin.push_back(ui->lineEditZCor->text().toDouble());
    return origin;
}

std::vector<double> Block::GetBlockDimensions() const {
    std::vector<double> origin;
    origin.push_back(ui->lineEditXLength->text().toDouble());
    origin.push_back(ui->lineEditYLength->text().toDouble());
    origin.push_back(ui->lineEditZLength->text().toDouble());
    return origin;
}

void Block::on_buttonBox_accepted()
{
    //auto z = ui->doubleSpinY->value();
}

