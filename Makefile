CXX = g++
CXXFLAGS = -std=c++14 -Wall -Wextra -pedantic -g
TARGET = calculator
SRC_DIR = ex3_eliyhoTsuri
BUILD_DIR = build

SOURCES = $(SRC_DIR)/Add.cpp \
          $(SRC_DIR)/CalcValidator.cpp \
          $(SRC_DIR)/Calculator.cpp \
          $(SRC_DIR)/CompValidator.cpp \
          $(SRC_DIR)/Compos.cpp \
          $(SRC_DIR)/Ln.cpp \
          $(SRC_DIR)/Log.cpp \
          $(SRC_DIR)/Multiple.cpp \
          $(SRC_DIR)/Poly.cpp \
          $(SRC_DIR)/SimpValidator.cpp \
          $(SRC_DIR)/Square.cpp \
          $(SRC_DIR)/main.cpp

OBJECTS = $(SOURCES:$(SRC_DIR)/%.cpp=$(BUILD_DIR)/%.o)

all: $(BUILD_DIR) $(TARGET)

$(BUILD_DIR):
	mkdir -p $(BUILD_DIR)

$(TARGET): $(OBJECTS)
	$(CXX) $(CXXFLAGS) -o $@ $^

$(BUILD_DIR)/%.o: $(SRC_DIR)/%.cpp
	$(CXX) $(CXXFLAGS) -c $< -o $@

clean:
	rm -rf $(BUILD_DIR) $(TARGET)

.PHONY: all clean
