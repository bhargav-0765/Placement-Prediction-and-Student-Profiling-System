document.addEventListener('DOMContentLoaded', function() {
    // 1. Interactive Roadmap Checklist
    const checkboxes = document.querySelectorAll('.roadmap-checkbox');
    const boosterBar = document.getElementById('booster-bar');
    const completedCountText = document.getElementById('completed-count');
    const totalCountText = document.getElementById('total-count');
    const potentialPackageText = document.getElementById('potential-package');
    
    let baseSalary = 0;
    if (potentialPackageText) {
        baseSalary = parseFloat(potentialPackageText.dataset.baseSalary || 0);
    }
    
    if (checkboxes.length > 0) {
        checkboxes.forEach(checkbox => {
            checkbox.addEventListener('change', function() {
                const itemId = this.dataset.itemId;
                const card = this.closest('.roadmap-item');
                
                // Call django API to save state
                const formData = new FormData();
                formData.append('item_id', itemId);
                
                fetch('/api/toggle-roadmap-item/', {
                    method: 'POST',
                    body: formData,
                    headers: {
                        'X-Requested-With': 'XMLHttpRequest'
                    }
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        if (data.completed) {
                            card.classList.add('completed');
                        } else {
                            card.classList.remove('completed');
                        }
                        
                        updateBoosterStats();
                    }
                })
                .catch(err => {
                    console.error("Roadmap toggle error:", err);
                    // Revert UI state on failure
                    this.checked = !this.checked;
                });
            });
        });
        
        // Run initial update
        updateBoosterStats();
    }
    
    function updateBoosterStats() {
        if (!checkboxes.length) return;
        
        let completed = 0;
        let bonusSalary = 0.0;
        
        checkboxes.forEach(chk => {
            if (chk.checked) {
                completed++;
                // Accumulate salary boost based on the item's impact weighting
                const impact = parseFloat(chk.dataset.impact || 0);
                bonusSalary += impact;
            }
        });
        
        const total = checkboxes.length;
        const percentage = Math.round((completed / total) * 100);
        
        // Update booster bar progress
        if (boosterBar) {
            boosterBar.style.width = `${percentage}%`;
        }
        
        // Update labels
        if (completedCountText) completedCountText.textContent = completed;
        if (totalCountText) totalCountText.textContent = total;
        
        // Update potential package with counting animation
        if (potentialPackageText) {
            const finalSalary = Math.round((baseSalary + bonusSalary) * 10) / 10;
            animateSalaryCount(potentialPackageText, parseFloat(potentialPackageText.textContent), finalSalary);
        }
    }
    
    function animateSalaryCount(element, start, end) {
        if (start === end) return;
        const duration = 400; // ms
        const startTime = performance.now();
        
        function update(currentTime) {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            
            // Ease out quad formula
            const ease = progress * (2 - progress);
            const currentVal = start + (end - start) * ease;
            
            element.textContent = currentVal.toFixed(1);
            
            if (progress < 1) {
                requestAnimationFrame(update);
            }
        }
        requestAnimationFrame(update);
    }
    
    // 2. SVG Radar Chart Drawing
    const radarPolygon = document.getElementById('user-radar-poly');
    if (radarPolygon) {
        const apt = parseFloat(radarPolygon.dataset.aptitude || 0);
        const verb = parseFloat(radarPolygon.dataset.verbal || 0);
        const core = parseFloat(radarPolygon.dataset.core || 0);
        const cod = parseFloat(radarPolygon.dataset.coding || 0);
        
        // Chart center is (160, 160), max radius is 100
        const cx = 160;
        const cy = 160;
        const maxR = 100;
        
        // Coordinates for the 4 axes (0: Top, 90: Right, 180: Bottom, 270: Left)
        // 1. Aptitude (Top): theta = -PI/2 (-90 deg)
        // 2. Verbal (Right): theta = 0 (0 deg)
        // 3. Core Subjects (Bottom): theta = PI/2 (90 deg)
        // 4. Coding (Left): theta = PI (180 deg)
        
        const getCoords = (score, angleRad) => {
            const r = (score / 100) * maxR;
            const x = cx + r * Math.cos(angleRad);
            const y = cy + r * Math.sin(angleRad);
            return `${x},${y}`;
        };
        
        const ptApt = getCoords(apt, -Math.PI / 2);
        const ptVerb = getCoords(verb, 0);
        const ptCore = getCoords(core, Math.PI / 2);
        const ptCod = getCoords(cod, Math.PI);
        
        const pointsString = `${ptApt} ${ptVerb} ${ptCore} ${ptCod}`;
        radarPolygon.setAttribute('points', pointsString);
        
        // Draw individual data dots on points
        const drawDot = (pointStr, id) => {
            const coords = pointStr.split(',');
            const dot = document.getElementById(id);
            if (dot) {
                dot.setAttribute('cx', coords[0]);
                dot.setAttribute('cy', coords[1]);
            }
        };
        
        drawDot(ptApt, 'dot-apt');
        drawDot(ptVerb, 'dot-verb');
        drawDot(ptCore, 'dot-core');
        drawDot(ptCod, 'dot-coding');
    }
});
