#include "block.h"
#include "ui_block.h"
#include <vector>

Block::Block(QWidget *parent)
    : QDialog(parent)
    , ui(new Ui::Block)
{
    ui->setupUi(this);
}

Block::~Block()
{
    delete ui;
}

std::vector<double> Block::GetOrigin() const {
    std::vector<double> origin;
    origin.push_back(ui->doubleSpinX->text().toDouble());
    origin.push_back(ui->doubleSpinY->value());
    origin.push_back(ui->doubleSpinZ->value());
    return origin;
}

std::vector<double> Block::GetBlockDimensions() const {
    std::vector<double> origin;
    origin.push_back(ui->doubleSpinXLength->value());
    origin.push_back(ui->doubleSpinYLength->value());
    origin.push_back(ui->doubleSpinZLength->value());
    return origin;
}

void Block::on_buttonBox_accepted()
{
    auto z = ui->doubleSpinY->value();
}

