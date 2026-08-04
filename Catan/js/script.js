// Конфигурация для 2-4 игроков (базовая игра)
const config24 = {
    layout: [3, 4, 5, 4, 3],
    tiles: {
        forest: 4,
        field: 4,
        pasture: 4,
        hill: 3,
        mountain: 3,
        desert: 1
    },
    numbers: [2, 3, 3, 4, 4, 5, 5, 6, 6, 8, 8, 9, 9, 10, 10, 11, 11, 12]
};

// Конфигурация для 5-6 игроков (базовая + расширение)
const config56 = {
    layout: [3, 4, 5, 6, 5, 4, 3],
    tiles: {
        forest: 6,
        field: 6,
        pasture: 6,
        hill: 5,
        mountain: 5,
        desert: 2
    },
    numbers: [2, 2, 3, 3, 3, 4, 4, 4, 5, 5, 5, 6, 6, 6, 8, 8, 8, 9, 9, 9, 10, 10, 10, 11, 11, 11, 12, 12]
};

// Русские названия типов
const tileNames = {
    forest: 'Лес',
    field: 'Пшеница',
    pasture: 'Овцы',
    hill: 'Глина',
    mountain: 'Камень',
    desert: 'Пустыня'
};

// Перемешивание массива
function shuffle(array) {
    const arr = [...array];
    for (let i = arr.length - 1; i > 0; i--) {
        const j = Math.floor(Math.random() * (i + 1));
        [arr[i], arr[j]] = [arr[j], arr[i]];
    }
    return arr;
}

// Создание массива тайлов
function createTiles(config) {
    const tiles = [];
    for (const [type, count] of Object.entries(config.tiles)) {
        for (let i = 0; i < count; i++) {
            tiles.push(type);
        }
    }
    return tiles;
}

// Получение соседей гекса
function getNeighbors(row, col, layout) {
    const neighbors = [];
    
    const isCurrentRowShifted = row > 0 && layout[row] > layout[row - 1];
    
    let offsets;
    
    if (isCurrentRowShifted) {
        offsets = [
            [-1, -1], [-1, 0],
            [0, -1], [0, 1],
            [1, -1], [1, 0]
        ];
    } else {
        offsets = [
            [-1, 0], [-1, 1],
            [0, -1], [0, 1],
            [1, 0], [1, 1]
        ];
    }
    
    for (const [dRow, dCol] of offsets) {
        const newRow = row + dRow;
        const newCol = col + dCol;
        
        if (newRow >= 0 && newRow < layout.length && 
            newCol >= 0 && newCol < layout[newRow]) {
            neighbors.push([newRow, newCol]);
        }
    }
    
    return neighbors;
}

// Получение соседей второго уровня
function getSecondLevelNeighbors(row, col, layout) {
    const firstLevel = getNeighbors(row, col, layout);
    const secondLevel = new Set();
    
    for (const [nRow, nCol] of firstLevel) {
        const neighbors = getNeighbors(nRow, nCol, layout);
        for (const [nnRow, nnCol] of neighbors) {
            if (!(nnRow === row && nnCol === col)) {
                const key = `${nnRow},${nnCol}`;
                secondLevel.add(key);
            }
        }
    }
    
    for (const [nRow, nCol] of firstLevel) {
        secondLevel.delete(`${nRow},${nCol}`);
    }
    
    return Array.from(secondLevel).map(key => {
        const [r, c] = key.split(',').map(Number);
        return [r, c];
    });
}

// Проверка конфликта тайлов
function hasConflict(tiles2D, row, col, layout) {
    const tileType = tiles2D[row][col].type;
    const neighbors = getNeighbors(row, col, layout);
    
    for (const [nRow, nCol] of neighbors) {
        if (tiles2D[nRow] && tiles2D[nRow][nCol] && tiles2D[nRow][nCol].type === tileType) {
            return true;
        }
    }
    
    return false;
}

// Проверка конфликта чисел
function hasNumberConflict(tiles2D, row, col, layout) {
    const currentNumber = tiles2D[row][col].number;
    if (!currentNumber) return false;
    
    const neighbors = getNeighbors(row, col, layout);
    
    for (const [nRow, nCol] of neighbors) {
        if (tiles2D[nRow] && tiles2D[nRow][nCol]) {
            const neighborNumber = tiles2D[nRow][nCol].number;
            
            if (!neighborNumber) continue;
            
            // Одинаковые числа рядом
            if (neighborNumber === currentNumber) {
                return true;
            }
            
            // 6 и 8 не должны быть рядом
            if ((currentNumber === 6 || currentNumber === 8) && 
                (neighborNumber === 6 || neighborNumber === 8)) {
                return true;
            }
        }
    }
    
    return false;
}

// Оценка позиции для тайла
function evaluatePosition(tiles2D, row, col, tileType, layout) {
    let score = 100;
    
    const firstNeighbors = getNeighbors(row, col, layout);
    
    for (const [nRow, nCol] of firstNeighbors) {
        if (tiles2D[nRow] && tiles2D[nRow][nCol]) {
            if (tiles2D[nRow][nCol].type === tileType) {
                score -= 1000;
            } else {
                score += 10;
            }
        }
    }
    
    const secondNeighbors = getSecondLevelNeighbors(row, col, layout);
    
    for (const [nRow, nCol] of secondNeighbors) {
        if (tiles2D[nRow] && tiles2D[nRow][nCol]) {
            if (tiles2D[nRow][nCol].type === tileType) {
                score += 5;
            } else {
                score += 2;
            }
        }
    }
    
    if (tileType === 'desert') {
        score += 50;
    }
    
    return score;
}

// Оценка позиции для числа
function evaluateNumberPosition(tiles2D, row, col, number, layout) {
    let score = 100;
    
    const firstNeighbors = getNeighbors(row, col, layout);
    
    for (const [nRow, nCol] of firstNeighbors) {
        if (tiles2D[nRow] && tiles2D[nRow][nCol]) {
            const neighborNumber = tiles2D[nRow][nCol].number;
            
            if (!neighborNumber) continue;
            
            // Одинаковое число рядом - очень плохо
            if (neighborNumber === number) {
                score -= 1000;
            }
            
            // 6 и 8 рядом - очень плохо
            if ((number === 6 || number === 8) && 
                (neighborNumber === 6 || neighborNumber === 8)) {
                score -= 1000;
            }
            
            // Разные числа рядом - хорошо
            if (neighborNumber !== number) {
                score += 10;
            }
        }
    }
    
    const secondNeighbors = getSecondLevelNeighbors(row, col, layout);
    
    for (const [nRow, nCol] of secondNeighbors) {
        if (tiles2D[nRow] && tiles2D[nRow][nCol]) {
            const neighborNumber = tiles2D[nRow][nCol].number;
            
            if (!neighborNumber) continue;
            
            // Одинаковое число через один - приемлемо
            if (neighborNumber === number) {
                score += 5;
            }
            
            // 6 и 8 через один - приемлемо
            if ((number === 6 || number === 8) && 
                (neighborNumber === 6 || neighborNumber === 8)) {
                score += 3;
            }
        }
    }
    
    return score;
}

// Найти лучшую позицию для тайла
function findBestPosition(tiles2D, tileType, availablePositions, layout) {
    let bestScore = -Infinity;
    let bestPosition = null;
    
    for (const [row, col] of availablePositions) {
        const score = evaluatePosition(tiles2D, row, col, tileType, layout);
        
        if (score > bestScore) {
            bestScore = score;
            bestPosition = [row, col];
        }
    }
    
    return { position: bestPosition, score: bestScore };
}

// Найти лучшую позицию для числа
function findBestNumberPosition(tiles2D, number, availablePositions, layout) {
    let bestScore = -Infinity;
    let bestPosition = null;
    
    for (const [row, col] of availablePositions) {
        const score = evaluateNumberPosition(tiles2D, row, col, number, layout);
        
        if (score > bestScore) {
            bestScore = score;
            bestPosition = [row, col];
        }
    }
    
    return { position: bestPosition, score: bestScore };
}

// Генерация тайлов
function generateTiles(config) {
    const tiles = shuffle(createTiles(config));
    const tiles2D = [];
    
    for (let row = 0; row < config.layout.length; row++) {
        tiles2D[row] = new Array(config.layout[row]).fill(null);
    }
    
    const allPositions = [];
    for (let row = 0; row < config.layout.length; row++) {
        for (let col = 0; col < config.layout[row]; col++) {
            allPositions.push([row, col]);
        }
    }
    
    for (const tileType of tiles) {
        const availablePositions = allPositions.filter(([row, col]) => 
            tiles2D[row][col] === null
        );
        
        if (availablePositions.length === 0) break;
        
        const { position } = findBestPosition(
            tiles2D, 
            tileType, 
            availablePositions, 
            config.layout
        );
        
        if (position) {
            const [row, col] = position;
            tiles2D[row][col] = { type: tileType, number: null };
        }
    }
    
    return tiles2D;
}

// Генерация чисел
function generateNumbers(tiles2D, config) {
    const numbers = shuffle([...config.numbers]);
    
    // Находим все позиции, где нужны числа (не пустыни)
    const allPositions = [];
    for (let row = 0; row < tiles2D.length; row++) {
        for (let col = 0; col < tiles2D[row].length; col++) {
            if (tiles2D[row][col].type !== 'desert') {
                allPositions.push([row, col]);
            }
        }
    }
    
    // Размещаем числа
    for (const number of numbers) {
        const availablePositions = allPositions.filter(([row, col]) => 
            tiles2D[row][col].number === null
        );
        
        if (availablePositions.length === 0) break;
        
        const { position } = findBestNumberPosition(
            tiles2D,
            number,
            availablePositions,
            config.layout
        );
        
        if (position) {
            const [row, col] = position;
            tiles2D[row][col].number = number;
        }
    }
}

// Исправление конфликтов тайлов
function fixConflicts(tiles2D, layout, maxIterations = 100) {
    let iteration = 0;
    let conflictsFixed = 0;
    
    while (iteration < maxIterations) {
        let hasAnyConflict = false;
        
        for (let row = 0; row < tiles2D.length; row++) {
            for (let col = 0; col < tiles2D[row].length; col++) {
                if (hasConflict(tiles2D, row, col, layout)) {
                    hasAnyConflict = true;
                    const currentTileType = tiles2D[row][col].type;
                    
                    console.log(`Итерация ${iteration + 1}: Конфликт тайла "${tileNames[currentTileType]}" в ряду ${row + 1}, позиция ${col + 1}`);
                    
                    let bestSwapRow = -1;
                    let bestSwapCol = -1;
                    let bestScore = -Infinity;
                    
                    for (let swapRow = 0; swapRow < tiles2D.length; swapRow++) {
                        for (let swapCol = 0; swapCol < tiles2D[swapRow].length; swapCol++) {
                            if (swapRow === row && swapCol === col) continue;
                            
                            const swapTileType = tiles2D[swapRow][swapCol].type;
                            
                            tiles2D[row][col].type = swapTileType;
                            tiles2D[swapRow][swapCol].type = currentTileType;
                            
                            const score1 = evaluatePosition(tiles2D, row, col, swapTileType, layout);
                            const score2 = evaluatePosition(tiles2D, swapRow, swapCol, currentTileType, layout);
                            const totalScore = score1 + score2;
                            
                            const conflict1 = hasConflict(tiles2D, row, col, layout);
                            const conflict2 = hasConflict(tiles2D, swapRow, swapCol, layout);
                            
                            tiles2D[row][col].type = currentTileType;
                            tiles2D[swapRow][swapCol].type = swapTileType;
                            
                            if (!conflict1 && !conflict2 && totalScore > bestScore) {
                                bestScore = totalScore;
                                bestSwapRow = swapRow;
                                bestSwapCol = swapCol;
                            }
                        }
                    }
                    
                    if (bestSwapRow !== -1) {
                        const temp = tiles2D[row][col].type;
                        tiles2D[row][col].type = tiles2D[bestSwapRow][bestSwapCol].type;
                        tiles2D[bestSwapRow][bestSwapCol].type = temp;
                        
                        conflictsFixed++;
                        console.log(`✓ Обмен тайлов: ряд ${row + 1} поз ${col + 1} <-> ряд ${bestSwapRow + 1} поз ${bestSwapCol + 1}`);
                    }
                }
            }
        }
        
        if (!hasAnyConflict) {
            console.log(`✓ Все конфликты тайлов исправлены за ${iteration + 1} итераций`);
            return true;
        }
        
        iteration++;
    }
    
    return false;
}

// Исправление конфликтов чисел
function fixNumberConflicts(tiles2D, layout, maxIterations = 100) {
    let iteration = 0;
    let conflictsFixed = 0;
    
    while (iteration < maxIterations) {
        let hasAnyConflict = false;
        
        for (let row = 0; row < tiles2D.length; row++) {
            for (let col = 0; col < tiles2D[row].length; col++) {
                if (tiles2D[row][col].type === 'desert') continue;
                
                if (hasNumberConflict(tiles2D, row, col, layout)) {
                    hasAnyConflict = true;
                    const currentNumber = tiles2D[row][col].number;
                    
                    console.log(`Итерация ${iteration + 1}: Конфликт числа "${currentNumber}" в ряду ${row + 1}, позиция ${col + 1}`);
                    
                    let bestSwapRow = -1;
                    let bestSwapCol = -1;
                    let bestScore = -Infinity;
                    
                    for (let swapRow = 0; swapRow < tiles2D.length; swapRow++) {
                        for (let swapCol = 0; swapCol < tiles2D[swapRow].length; swapCol++) {
                            if (swapRow === row && swapCol === col) continue;
                            if (tiles2D[swapRow][swapCol].type === 'desert') continue;
                            
                            const swapNumber = tiles2D[swapRow][swapCol].number;
                            
                            tiles2D[row][col].number = swapNumber;
                            tiles2D[swapRow][swapCol].number = currentNumber;
                            
                            const score1 = evaluateNumberPosition(tiles2D, row, col, swapNumber, layout);
                            const score2 = evaluateNumberPosition(tiles2D, swapRow, swapCol, currentNumber, layout);
                            const totalScore = score1 + score2;
                            
                            const conflict1 = hasNumberConflict(tiles2D, row, col, layout);
                            const conflict2 = hasNumberConflict(tiles2D, swapRow, swapCol, layout);
                            
                            tiles2D[row][col].number = currentNumber;
                            tiles2D[swapRow][swapCol].number = swapNumber;
                            
                            if (!conflict1 && !conflict2 && totalScore > bestScore) {
                                bestScore = totalScore;
                                bestSwapRow = swapRow;
                                bestSwapCol = swapCol;
                            }
                        }
                    }
                    
                    if (bestSwapRow !== -1) {
                        const temp = tiles2D[row][col].number;
                        tiles2D[row][col].number = tiles2D[bestSwapRow][bestSwapCol].number;
                        tiles2D[bestSwapRow][bestSwapCol].number = temp;
                        
                        conflictsFixed++;
                        console.log(`✓ Обмен чисел: ряд ${row + 1} поз ${col + 1} <-> ряд ${bestSwapRow + 1} поз ${bestSwapCol + 1}`);
                    }
                }
            }
        }
        
        if (!hasAnyConflict) {
            console.log(`✓ Все конфликты чисел исправлены за ${iteration + 1} итераций`);
            return true;
        }
        
        iteration++;
    }
    
    return false;
}

// УЛУЧШЕННАЯ ОТЛАДКА с числами
function debugMap(tiles2D, layout) {
    console.log('\n═══════════ ПРОВЕРКА КАРТЫ ═══════════');
    
    let tileConflicts = 0;
    let numberConflicts = 0;
    
    for (let row = 0; row < tiles2D.length; row++) {
        console.log(`\n--- РЯД ${row + 1} (${layout[row]} гексов) ---`);
        
        for (let col = 0; col < tiles2D[row].length; col++) {
            const hex = tiles2D[row][col];
            const neighbors = getNeighbors(row, col, layout);
            
            const numberStr = hex.number ? `[${hex.number}]` : '[–]';
            console.log(`\n📍 Ряд ${row + 1}, поз ${col + 1} = ${tileNames[hex.type]} ${numberStr}`);
            console.log('   Соседи:');
            
            neighbors.forEach(([r, c]) => {
                const nHex = tiles2D[r][c];
                const nNumberStr = nHex.number ? `[${nHex.number}]` : '[–]';
                console.log(`      • Ряд ${r + 1}, поз ${c + 1} = ${tileNames[nHex.type]} ${nNumberStr}`);
            });
            
            // Проверка конфликтов тайлов
            const tileConflictNeighbors = neighbors.filter(([r, c]) => 
                tiles2D[r][c].type === hex.type
            );
            
            if (tileConflictNeighbors.length > 0) {
                tileConflicts++;
                console.log(`   ⚠️ КОНФЛИКТ ТАЙЛОВ!`);
                tileConflictNeighbors.forEach(([r, c]) => {
                    console.log(`      ❌ Ряд ${r + 1}, поз ${c + 1} = ${tileNames[tiles2D[r][c].type]}`);
                });
            }
            
            // Проверка конфликтов чисел
            if (hex.number) {
                const numberConflictNeighbors = neighbors.filter(([r, c]) => {
                    const nHex = tiles2D[r][c];
                    if (!nHex.number) return false;
                    
                    // Одинаковые числа
                    if (nHex.number === hex.number) return true;
                    
                    // 6 и 8 рядом
                    if ((hex.number === 6 || hex.number === 8) && 
                        (nHex.number === 6 || nHex.number === 8)) {
                        return true;
                    }
                    
                    return false;
                });
                
                if (numberConflictNeighbors.length > 0) {
                    numberConflicts++;
                    console.log(`   ⚠️ КОНФЛИКТ ЧИСЕЛ!`);
                    numberConflictNeighbors.forEach(([r, c]) => {
                        const nHex = tiles2D[r][c];
                        console.log(`      ❌ Ряд ${r + 1}, поз ${c + 1} = ${tileNames[nHex.type]} [${nHex.number}]`);
                    });
                }
            }
        }
    }
    
    console.log('\n═══════════ ИТОГ ═══════════');
    if (tileConflicts === 0 && numberConflicts === 0) {
        console.log('✅ Конфликтов не найдено! Карта идеальна!');
    } else {
        if (tileConflicts > 0) {
            console.log(`❌ Найдено конфликтов тайлов: ${tileConflicts}`);
        }
        if (numberConflicts > 0) {
            console.log(`❌ Найдено конфликтов чисел: ${numberConflicts}`);
        }
    }
    console.log('═══════════════════════════════════════\n');
}

// Отрисовка карты
function renderMap(tiles2D) {
    const hexGrid = document.getElementById('hexGrid');
    hexGrid.innerHTML = '';
    
    let animationDelay = 0;
    
    tiles2D.forEach((row, rowIndex) => {
        const rowDiv = document.createElement('div');
        rowDiv.className = `hex-row row-${rowIndex + 1}`;
        
        row.forEach((hex, colIndex) => {
            const hexDiv = document.createElement('div');
            hexDiv.className = 'hex';
            hexDiv.setAttribute('data-type', hex.type);
            
            let numberHTML = '';
            if (hex.number) {
                hexDiv.setAttribute('data-number', hex.number);
                const isRed = hex.number === 6 || hex.number === 8;
                numberHTML = `<span class="number ${isRed ? 'red' : ''}">${hex.number}</span>`;
            }
            
            hexDiv.innerHTML = `
                <div class="hex-inner">
                    <div class="hex-content">
                        ${numberHTML}
                    </div>
                </div>
            `;
            
            hexDiv.style.animationDelay = `${animationDelay * 0.05}s`;
            animationDelay++;
            
            rowDiv.appendChild(hexDiv);
        });
        
        hexGrid.appendChild(rowDiv);
    });
}

// Главная функция генерации
function generateMap() {
    const mode = document.querySelector('input[name="mode"]:checked').value;
    const config = mode === '2-4' ? config24 : config56;
    
    console.clear();
    console.log('═══════════════════════════════════════');
    console.log(`🎲 Генерация карты для ${mode} игроков`);
    console.log('═══════════════════════════════════════\n');
    
    // Генерируем тайлы
    console.log('🔨 Генерация тайлов...');
    const tiles2D = generateTiles(config);
    
    console.log('🔧 Исправление конфликтов тайлов...\n');
    const tilesSuccess = fixConflicts(tiles2D, config.layout);
    
    if (!tilesSuccess) {
        console.warn('⚠️ Не удалось полностью исправить конфликты тайлов');
    }
    
    // Генерируем числа
    console.log('\n🔢 Генерация чисел...');
    generateNumbers(tiles2D, config);
    
    console.log('🔧 Исправление конфликтов чисел...\n');
    const numbersSuccess = fixNumberConflicts(tiles2D, config.layout);
    
    if (!numbersSuccess) {
        console.warn('⚠️ Не удалось полностью исправить конфликты чисел');
    }
    
    if (tilesSuccess && numbersSuccess) {
        console.log('\n✅ Карта успешно сгенерирована!');
    } else {
        console.log('\n⚠️ Карта сгенерирована с предупреждениями');
    }
    
    // Отладка финальной карты
    debugMap(tiles2D, config.layout);
    
    // Отрисовка
    renderMap(tiles2D);
}

// Генерируем карту при загрузке страницы
window.addEventListener('load', () => {
    generateMap();
});