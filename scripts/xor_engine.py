    def train(self, epochs: int = 10000, lr: float = 0.5) -> float:
        from circadian import CircadianRhythm
        
        # Expand input size to 8 to handle the complex environmental signals
        self.W = self.rng.normal(size=(8, self.W.shape[1])) 
        self.b = np.zeros((1, self.W.shape[1]))
        
        subconscious = SubconsciousMesh(self.rng)
        ecosystem = AgentEcosystem()
        circadian = CircadianRhythm()
        
        # If it's a new day (no manifest or resting), run Morning Triage
        if not circadian.manifest or circadian.manifest.get("consolidation_complete"):
            circadian.morning_triage(self.rng)

        # Fetch the current mission-critical target
        target_data = circadian.get_current_target()
        
        if target_data is None:
            logging.info("CIRCADIAN: No pending targets. Brain is in consolidation/rest phase.")
            return 0.0

        X_task, y_task, signal_id = target_data
        logging.info(f"DEEP WORK: Focusing exclusively on Mission-Critical Signal {signal_id} for up to 18 hours...")

        # Train until excellence is achieved (Loss < 0.001) or epochs run out
        for epoch in range(epochs):
            h, p = self.forward(X_task)
            loss = np.mean(np.square(p - y_task))
            
            # THE EXCELLENCE GATE
            if loss < 0.001:
                logging.info(f"DEEP WORK: Signal {signal_id} resolved with excellence (Loss: {loss:.6f}).")
                circadian.mark_resolved(signal_id)
                break

            # Standard Backpropagation
            d = (p - y_task) * p * (1 - p) / X_task.shape[0]
            g = (d @ self.V.T) * h * (1 - h)
            self.V -= (h.T @ d) * lr
            self.c -= d.sum(axis=0) * lr
            self.W -= (X_task.T @ g) * lr
            self.b -= g.sum(axis=0) * lr
            
            # Subconscious agents assist ONLY on this specific signal
            if epoch % 200 == 0 and epoch > 0:
                agent_action = WendyExecutive.evaluate_and_apply(self, subconscious, X_task, y_task, epoch, ecosystem)
                self.last_active_agent = agent_action

        ecosystem.export_ledger()
        return loss

    def export_state(self, filepath: str) -> None:
        # ... [Keep existing export logic, ensure architecture reflects input: 8] ...
