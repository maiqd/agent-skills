# Refactor Command

This command provides guidelines for refactoring code.

## Purpose
Help maintain code quality through systematic refactoring.

## Usage
Use this command when improving existing code without changing its functionality.

## Steps
1. Identify code that needs refactoring
2. Write or update tests to ensure current behavior is preserved
3. Make incremental changes
4. Run tests after each change
5. Review and optimize

## Refactoring Checklist
- [ ] Remove duplicate code
- [ ] Simplify complex functions
- [ ] Improve variable and function names
- [ ] Extract reusable components
- [ ] Update documentation
- [ ] Ensure all tests pass

## Best Practices
- Refactor in small, testable increments
- Keep commits focused and atomic
- Don't mix refactoring with feature additions
- Maintain backwards compatibility when possible

## Example Areas
- Extract magic numbers into named constants
- Split large functions into smaller ones
- Convert callbacks to async/await
- Organize imports and dependencies
